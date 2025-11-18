"""
ML Predictor for Community Impact Analysis
Predicts health risk rates and recommends communities to serve
"""
import pandas as pd
import numpy as np
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import logging
import hashlib

logger = logging.getLogger(__name__)


class CommunityPredictor:
    """
    Predicts community impact and generates recommendations
    Uses statistical analysis and pattern matching from historical events data
    """

    def __init__(self):
        self.trained = False
        self.avg_risk_rate = 0.0
        self.avg_attendance = 0.0
        self.risk_by_insurance_none = {}
        self.state_avg_risk = {}
        self.avg_poverty_rate = 25.0
        self.poverty_std = 5.0
        self.avg_population = 20000.0
        self.population_std = 5000.0

    def train(self, events_df: pd.DataFrame):
        """
        Train the predictor with historical events data

        Args:
            events_df: DataFrame with aggregated ZIP code features
        """
        if events_df.empty:
            logger.warning("No training data provided")
            return

        # Calculate baseline statistics
        self.avg_risk_rate = events_df['risk_rate'].mean()
        self.avg_attendance = events_df['total_served'].mean()

        # Risk correlation with no insurance
        if 'insurance_none_pct' in events_df.columns:
            # Bin insurance_none into categories for pattern matching
            events_df['insurance_bin'] = pd.cut(
                events_df['insurance_none_pct'],
                bins=[0, 10, 20, 30, 100],
                labels=['low', 'medium', 'high', 'very_high']
            )
            self.risk_by_insurance_none = events_df.groupby('insurance_bin')['risk_rate'].mean().to_dict()

        # State-level averages
        self.state_avg_risk = events_df.groupby('state')['risk_rate'].mean().to_dict()

        if 'poverty_rate' in events_df.columns:
            poverty_series = events_df['poverty_rate'].dropna()
            if not poverty_series.empty:
                self.avg_poverty_rate = float(poverty_series.mean())
                self.poverty_std = float(poverty_series.std(ddof=0) or 5.0)

        if 'population' in events_df.columns:
            population_series = events_df['population'].dropna()
            if not population_series.empty:
                self.avg_population = float(population_series.mean())
                self.population_std = float(population_series.std(ddof=0) or 5000.0)

        self.trained = True
        logger.info(f"Trained predictor on {len(events_df)} ZIP codes")
        logger.info(f"Avg risk rate: {self.avg_risk_rate:.2f}%")
        logger.info(f"Avg attendance: {self.avg_attendance:.0f}")

    def predict_risk_rate(self, zipcode_data: Dict) -> float:
        """
        Predict risk rate for a new ZIP code

        Uses pattern matching and statistical inference
        """
        # Handle NaN in average risk rate
        base_risk = self.avg_risk_rate if not np.isnan(self.avg_risk_rate) else 25.0

        if not self.trained:
            return base_risk

        # Start with state average if available
        state = zipcode_data.get('state')
        predicted_risk = self.state_avg_risk.get(state, base_risk)

        # Handle NaN in predicted risk
        if np.isnan(predicted_risk):
            predicted_risk = base_risk

        # Adjust based on insurance coverage pattern
        insurance_none_pct = zipcode_data.get('insurance_none_pct', 0)
        if insurance_none_pct > 30:
            insurance_bin = 'very_high'
        elif insurance_none_pct > 20:
            insurance_bin = 'high'
        elif insurance_none_pct > 10:
            insurance_bin = 'medium'
        else:
            insurance_bin = 'low'

        insurance_risk = self.risk_by_insurance_none.get(insurance_bin, predicted_risk)

        # Handle NaN in insurance risk
        if np.isnan(insurance_risk):
            insurance_risk = predicted_risk

        # Weight: 60% state avg, 40% insurance pattern
        predicted_risk = (predicted_risk * 0.6) + (insurance_risk * 0.4)

        # Poverty adjustment
        poverty_rate = zipcode_data.get('poverty_rate')
        if poverty_rate is not None:
            baseline = self.avg_poverty_rate or 25.0
            spread = self.poverty_std if self.poverty_std and self.poverty_std > 0 else 5.0
            normalized = (poverty_rate - baseline) / spread
            predicted_risk += normalized * 4.0  # 4% per standard deviation

        # Population adjustment
        population = zipcode_data.get('population')
        if population is not None and population > 0:
            baseline_pop = self.avg_population or 20000.0
            spread_pop = self.population_std if self.population_std and self.population_std > 0 else max(baseline_pop * 0.25, 1)
            normalized_pop = (population - baseline_pop) / spread_pop
            predicted_risk += normalized_pop * 2.5  # smaller effect than poverty

        # Deterministic zipcode jitter to avoid identical values
        zipcode = zipcode_data.get('zipcode')
        if zipcode:
            hash_value = int(hashlib.sha256(str(zipcode).encode()).hexdigest(), 16)
            jitter = ((hash_value % 11) - 5) * 0.35  # range approx [-1.75, +1.75]
            predicted_risk += jitter

        # Clamp result to reasonable bounds and handle NaN
        if np.isnan(predicted_risk):
            predicted_risk = base_risk

        predicted_risk = float(predicted_risk)
        predicted_risk = max(5.0, min(predicted_risk, 95.0))

        return predicted_risk

    def predict_attendance(self, zipcode_data: Dict) -> int:
        """
        Predict expected attendance for a new ZIP code

        Based on population and historical averages
        """
        # Use population if available, otherwise use average
        population = zipcode_data.get('population', 0)

        if population and population > 0:
            # Estimate 0.5% of population will attend
            predicted = int(population * 0.005)
            # Cap between reasonable bounds
            return max(50, min(predicted, 300))

        # Handle NaN or zero attendance
        if np.isnan(self.avg_attendance) or self.avg_attendance == 0:
            return 150  # Default reasonable value

        return int(self.avg_attendance)

    def calculate_priority_score(
        self,
        zipcode: str,
        predicted_risk_rate: float,
        predicted_attendance: int,
        last_visit_date: Optional[datetime],
        poverty_rate: float = 0.0
    ) -> float:
        """
        Calculate priority score (0-100) for a community

        Higher score = higher priority to visit

        Factors:
        - Predicted risk rate (40%)
        - Time since last visit (30%)
        - Predicted attendance (20%)
        - Poverty rate (10%)
        """
        # Risk score (0-40 points)
        risk_score = min((predicted_risk_rate / 50) * 40, 40)

        # Time since last visit score (0-30 points)
        if last_visit_date is None:
            time_score = 30  # Never visited = max points
        else:
            days_since = (datetime.now().date() - last_visit_date).days
            time_score = min((days_since / 365) * 30, 30)

        # Attendance score (0-20 points)
        attendance_score = min((predicted_attendance / 200) * 20, 20)

        # Poverty score (0-10 points)
        poverty_score = min((poverty_rate / 50) * 10, 10)

        total_score = risk_score + time_score + attendance_score + poverty_score

        return min(total_score, 100)

    def generate_recommendations(
        self,
        visited_zipcodes: List[str],
        all_zipcodes: List[Dict],
        limit: int = 10
    ) -> List[Dict]:
        """
        Generate top community recommendations

        Args:
            visited_zipcodes: List of ZIP codes already visited
            all_zipcodes: All available ZIP codes with metadata
            limit: Number of recommendations to return

        Returns:
            List of recommendations sorted by priority
        """
        self.update_dynamic_baselines(all_zipcodes)

        recommendations = []

        for zip_data in all_zipcodes:
            zipcode = zip_data.get('zipcode')

            # Skip if already visited recently (within 6 months)
            if zipcode in visited_zipcodes:
                last_visit = zip_data.get('last_visit_date')
                if last_visit:
                    if isinstance(last_visit, str):
                        last_visit = datetime.fromisoformat(last_visit).date()
                    if (datetime.now().date() - last_visit).days < 180:
                        continue  # Skip recent visits

            # Predict metrics
            predicted_risk_rate = self.predict_risk_rate(zip_data)
            predicted_attendance = self.predict_attendance(zip_data)

            # Get last visit date
            last_visit = zip_data.get('last_visit_date')
            if isinstance(last_visit, str):
                last_visit = datetime.fromisoformat(last_visit).date()

            # Calculate priority
            priority_score = self.calculate_priority_score(
                zipcode=zipcode,
                predicted_risk_rate=predicted_risk_rate,
                predicted_attendance=predicted_attendance,
                last_visit_date=last_visit,
                poverty_rate=zip_data.get('poverty_rate', 0)
            )

            # Calculate predicted high-risk count
            predicted_high_risk = int((predicted_risk_rate / 100) * predicted_attendance)

            # Generate reasons
            reasons = []
            if predicted_risk_rate > self.avg_risk_rate:
                reasons.append(f"Above average risk rate ({predicted_risk_rate:.1f}% vs {self.avg_risk_rate:.1f}%)")
            if last_visit is None:
                reasons.append("Never visited")
            elif (datetime.now().date() - last_visit).days > 180:
                reasons.append(f"Last visit: {(datetime.now().date() - last_visit).days} days ago")
            if zip_data.get('poverty_rate', 0) > 20:
                reasons.append(f"High poverty rate ({zip_data.get('poverty_rate', 0):.1f}%)")

            recommendation = {
                'zipcode': zipcode,
                'city': zip_data.get('city', 'Unknown'),
                'state': zip_data.get('state', 'Unknown'),
                'priority_score': round(priority_score, 1),
                'priority_level': self._get_priority_level(priority_score),
                'predicted_risk_rate': round(predicted_risk_rate, 1),
                'predicted_attendance': predicted_attendance,
                'predicted_high_risk_count': predicted_high_risk,
                'reasons': reasons,
                'last_visit': last_visit.isoformat() if last_visit else None,
                'poverty_rate': zip_data.get('poverty_rate', 0)
            }

            recommendations.append(recommendation)

        # Sort by priority score
        recommendations.sort(key=lambda x: x['priority_score'], reverse=True)

        return recommendations[:limit]

    @staticmethod
    def _get_priority_level(score: float) -> str:
        """Convert priority score to level"""
        if score >= 80:
            return 'critical'
        elif score >= 60:
            return 'high'
        elif score >= 40:
            return 'medium'
        else:
            return 'low'

    def get_demographic_insights(self, events_df: pd.DataFrame) -> Dict:
        """
        Analyze demographic patterns in health risks

        Returns insights about which demographics have highest risks
        """
        if events_df.empty:
            return {}

        safe_avg_risk = round(float(self.avg_risk_rate), 1) if not np.isnan(self.avg_risk_rate) else 0.0
        safe_avg_attendance = int(self.avg_attendance) if not np.isnan(self.avg_attendance) else 0

        insights = {
            'overall_stats': {
                'avg_risk_rate': safe_avg_risk,
                'avg_attendance': safe_avg_attendance,
                'total_events': len(events_df)
            },
            'risk_by_state': {},
            'insurance_impact': {
                'avg_risk_with_low_coverage': 0.0,
                'avg_risk_with_high_coverage': 0.0
            },
            'top_risk_zipcodes': []
        }

        # Risk by state with NaN-safe values
        state_group = events_df.groupby('state')['risk_rate'].mean()
        state_group = state_group.dropna()
        insights['risk_by_state'] = {
            state: round(float(rate), 1)
            for state, rate in state_group.items()
            if state
        }

        # Insurance impact with safe fallbacks
        if 'insurance_none_pct' in events_df.columns:
            low_coverage_mask = events_df['insurance_none_pct'] > 20
            high_coverage_mask = ~low_coverage_mask

            low_avg = events_df.loc[low_coverage_mask, 'risk_rate'].mean()
            high_avg = events_df.loc[high_coverage_mask, 'risk_rate'].mean()

            insights['insurance_impact'] = {
                'avg_risk_with_low_coverage': round(float(low_avg), 1) if not np.isnan(low_avg) else 0.0,
                'avg_risk_with_high_coverage': round(float(high_avg), 1) if not np.isnan(high_avg) else 0.0
            }

        # Top risk ZIP codes
        valid_events = events_df.dropna(subset=['risk_rate'])
        top_risk = valid_events.nlargest(5, 'risk_rate')[['zipcode', 'city', 'state', 'risk_rate']].to_dict('records')
        insights['top_risk_zipcodes'] = [
            {
                'zipcode': r['zipcode'],
                'city': r['city'],
                'state': r['state'],
                'risk_rate': round(r['risk_rate'], 1)
            }
            for r in top_risk
        ]

        return insights

    def update_dynamic_baselines(self, zipcodes: List[Dict]) -> None:
        """Update average poverty and population values from available zipcode data"""
        if not zipcodes:
            return

        poverty_values = [z.get('poverty_rate') for z in zipcodes if z.get('poverty_rate') is not None]
        if poverty_values:
            self.avg_poverty_rate = float(np.mean(poverty_values))
            std = float(np.std(poverty_values))
            self.poverty_std = std if std > 0 else 5.0

        population_values = [z.get('population') for z in zipcodes if z.get('population')]
        if population_values:
            self.avg_population = float(np.mean(population_values))
            std = float(np.std(population_values))
            self.population_std = std if std > 0 else max(self.avg_population * 0.25, 1.0)
