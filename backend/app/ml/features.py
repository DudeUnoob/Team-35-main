"""
Feature Engineering for ML Models
Extracts and transforms features from events data
"""
import pandas as pd
from typing import Dict, List
import logging

logger = logging.getLogger(__name__)


class FeatureEngineer:
    """Extracts features from events data for ML models"""

    @staticmethod
    def calculate_risk_rate(event: Dict) -> float:
        """Calculate overall risk rate for an event"""
        total = event.get('total_served', 0)
        if total == 0:
            return 0.0

        high_risk = (
            event.get('high_cholesterol', 0) +
            event.get('high_blood_pressure', 0) +
            event.get('high_a1c', 0) +
            event.get('high_lpa', 0)
        )
        # Average risk rate (some people may have multiple risks)
        return (high_risk / total) * 100

    @staticmethod
    def calculate_insurance_none_rate(event: Dict) -> float:
        """Calculate percentage without insurance"""
        total = event.get('total_served', 0)
        if total == 0:
            return 0.0
        return (event.get('insurance_none', 0) / total) * 100

    @staticmethod
    def calculate_age_distribution(event: Dict) -> Dict[str, float]:
        """Calculate age distribution percentages"""
        total = event.get('total_served', 0)
        if total == 0:
            return {}

        return {
            'age_0_17_pct': (event.get('age_0_17', 0) / total) * 100,
            'age_18_25_pct': (event.get('age_18_25', 0) / total) * 100,
            'age_26_34_pct': (event.get('age_26_34', 0) / total) * 100,
            'age_35_44_pct': (event.get('age_35_44', 0) / total) * 100,
            'age_45_54_pct': (event.get('age_45_54', 0) / total) * 100,
            'age_55_64_pct': (event.get('age_55_64', 0) / total) * 100,
            'age_65_plus_pct': (event.get('age_65_plus', 0) / total) * 100,
        }

    @staticmethod
    def extract_features(events: List[Dict]) -> pd.DataFrame:
        """
        Extract ML features from events data

        Returns DataFrame with features for each event
        """
        features = []

        for event in events:
            total = event.get('total_served', 0)
            if total == 0:
                continue  # Skip events with no data

            feature_row = {
                # Location
                'zipcode': event.get('zipcode'),
                'city': event.get('city'),
                'state': event.get('state'),

                # Totals
                'total_served': total,

                # Risk rates
                'risk_rate': FeatureEngineer.calculate_risk_rate(event),
                'cholesterol_rate': (event.get('high_cholesterol', 0) / total) * 100,
                'bp_rate': (event.get('high_blood_pressure', 0) / total) * 100,
                'a1c_rate': (event.get('high_a1c', 0) / total) * 100,
                'lpa_rate': (event.get('high_lpa', 0) / total) * 100,

                # Demographics
                'female_pct': (event.get('female', 0) / total) * 100,
                'male_pct': (event.get('male', 0) / total) * 100,

                # Insurance
                'insurance_none_pct': FeatureEngineer.calculate_insurance_none_rate(event),
                'medicaid_pct': (event.get('insurance_medicaid', 0) / total) * 100,
                'medicare_pct': (event.get('insurance_medicare', 0) / total) * 100,
                'private_pct': (event.get('insurance_private', 0) / total) * 100,

                # Age distribution
                **FeatureEngineer.calculate_age_distribution(event),

                # Date
                'date': event.get('date')
            }

            features.append(feature_row)

        df = pd.DataFrame(features)
        logger.info(f"Extracted features for {len(df)} events")
        return df

    @staticmethod
    def aggregate_by_zipcode(features_df: pd.DataFrame) -> pd.DataFrame:
        """
        Aggregate features by ZIP code for community-level predictions
        """
        if features_df.empty:
            return pd.DataFrame()

        # Aggregate metrics by ZIP code
        zip_agg = features_df.groupby('zipcode').agg({
            'total_served': 'sum',
            'risk_rate': 'mean',
            'cholesterol_rate': 'mean',
            'bp_rate': 'mean',
            'a1c_rate': 'mean',
            'lpa_rate': 'mean',
            'insurance_none_pct': 'mean',
            'date': 'max'  # Last visit date
        }).reset_index()

        # Add city and state (take first occurrence)
        location = features_df.groupby('zipcode')[['city', 'state']].first().reset_index()
        zip_agg = zip_agg.merge(location, on='zipcode', how='left')

        logger.info(f"Aggregated {len(zip_agg)} unique ZIP codes")
        return zip_agg
