import { AlertCircle, X, Bell } from "lucide-react";
import { useState } from "react";
import { Alert, AlertDescription } from "@/components/ui/alert";
import { Button } from "@/components/ui/button";

interface Notification {
  id: string;
  title: string;
  message: string;
  date: string;
  type: "policy" | "update" | "alert";
}

const mockNotifications: Notification[] = [
  {
    id: "1",
    title: "Updated Screening Protocol",
    message: "New guidelines for cholesterol screening have been implemented as of October 1st, 2025.",
    date: "2025-10-01",
    type: "policy"
  },
  {
    id: "2",
    title: "Insurance Coverage Update",
    message: "Medicare now covers additional preventive screenings. Update patient records accordingly.",
    date: "2025-09-28",
    type: "update"
  }
];

export const PolicyNotifications = () => {
  const [notifications, setNotifications] = useState(mockNotifications);
  const [isExpanded, setIsExpanded] = useState(true);

  const dismissNotification = (id: string) => {
    setNotifications(notifications.filter(n => n.id !== id));
  };

  if (notifications.length === 0) return null;

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Bell className="h-5 w-5 text-primary" />
          <h3 className="text-lg font-semibold text-foreground">
            Policy Updates & Notifications
          </h3>
        </div>
        <Button
          variant="ghost"
          size="sm"
          onClick={() => setIsExpanded(!isExpanded)}
        >
          {isExpanded ? "Hide" : "Show"} ({notifications.length})
        </Button>
      </div>

      {isExpanded && (
        <div className="space-y-2">
          {notifications.map((notification) => (
            <Alert key={notification.id} className="bg-primary/5 border-primary/20">
              <AlertCircle className="h-4 w-4 text-primary" />
              <AlertDescription className="flex items-start justify-between gap-4">
                <div className="flex-1">
                  <p className="font-semibold text-foreground mb-1">
                    {notification.title}
                  </p>
                  <p className="text-sm text-muted-foreground">
                    {notification.message}
                  </p>
                  <p className="text-xs text-muted-foreground mt-2">
                    {new Date(notification.date).toLocaleDateString()}
                  </p>
                </div>
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => dismissNotification(notification.id)}
                  className="h-6 w-6 p-0"
                >
                  <X className="h-4 w-4" />
                </Button>
              </AlertDescription>
            </Alert>
          ))}
        </div>
      )}
    </div>
  );
};
