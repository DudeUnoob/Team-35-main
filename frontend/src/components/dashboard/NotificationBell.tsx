import { Bell } from "lucide-react";
import { useNotifications } from "@/contexts/NotificationContext";
import { cn } from "@/lib/utils";
import { Link } from "react-router-dom";

export const NotificationBell = () => {
  const { unreadCount, isConnected } = useNotifications();

  return (
    <Link
      to="/notifications"
      className="relative inline-flex items-center justify-center p-2 rounded-lg hover:bg-secondary transition-colors"
      title={`${unreadCount} unread notifications`}
    >
      <Bell className={cn(
        "h-5 w-5",
        unreadCount > 0 ? "text-primary" : "text-muted-foreground"
      )} />

      {unreadCount > 0 && (
        <span className="absolute -top-1 -right-1 flex items-center justify-center min-w-[20px] h-5 px-1 text-xs font-bold text-white bg-red-500 rounded-full animate-pulse">
          {unreadCount > 99 ? '99+' : unreadCount}
        </span>
      )}

      {/* Connection status indicator */}
      <span className={cn(
        "absolute bottom-0 right-0 w-2 h-2 rounded-full border border-background",
        isConnected ? "bg-green-500" : "bg-gray-400"
      )} />
    </Link>
  );
};
