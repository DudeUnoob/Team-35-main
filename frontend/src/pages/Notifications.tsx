import { useState, useEffect } from 'react';
import { useNotifications, PolicyAlert } from '@/contexts/NotificationContext';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { ScrollArea } from '@/components/ui/scroll-area';
import { Separator } from '@/components/ui/separator';
import {
  AlertCircle,
  Eye,
  CheckCircle,
  Trash2,
  ExternalLink,
  Calendar,
  AlertTriangle,
  Info,
  CheckCheck,
  Wifi,
  WifiOff
} from 'lucide-react';
import { cn } from '@/lib/utils';
import { format } from 'date-fns';

const Notifications = () => {
  const {
    notifications,
    unreadCount,
    isConnected,
    markAsRead,
    markAllAsRead,
    markAsHandled,
    clearNotification,
    clearAllNotifications
  } = useNotifications();

  const [filter, setFilter] = useState<'all' | 'unread' | 'urgent'>('all');

  const filteredNotifications = notifications.filter(n => {
    if (filter === 'unread') return !n.read;
    if (filter === 'urgent') return n.type === 'URGENT';
    return true;
  });

  const urgentCount = notifications.filter(n => n.type === 'URGENT' && !n.read).length;

  return (
    <div className="min-h-screen bg-background p-4 md:p-8">
      <div className="max-w-6xl mx-auto">
        {/* Header */}
        <div className="mb-6">
          <div className="flex items-center justify-between mb-2">
            <div>
              <h1 className="text-3xl font-bold text-foreground">Policy Notifications</h1>
              <p className="text-muted-foreground mt-1">
                Real-time policy alerts and updates
              </p>
            </div>
            <div className="flex items-center gap-2">
              <Badge variant={isConnected ? "default" : "secondary"} className="gap-1">
                {isConnected ? (
                  <>
                    <Wifi className="h-3 w-3" />
                    Live
                  </>
                ) : (
                  <>
                    <WifiOff className="h-3 w-3" />
                    Offline
                  </>
                )}
              </Badge>
            </div>
          </div>

          {/* Stats */}
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mt-4">
            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Total Alerts
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">{notifications.length}</div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Unread
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-blue-600">{unreadCount}</div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Urgent
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-red-600">{urgentCount}</div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-medium text-muted-foreground">
                  Read
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold text-green-600">
                  {notifications.length - unreadCount}
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Actions */}
          <div className="flex items-center gap-2 mt-4">
            <Button
              onClick={markAllAsRead}
              variant="outline"
              size="sm"
              disabled={unreadCount === 0}
            >
              <CheckCheck className="h-4 w-4 mr-2" />
              Mark All Read
            </Button>
            <Button
              onClick={clearAllNotifications}
              variant="outline"
              size="sm"
              disabled={notifications.length === 0}
            >
              <Trash2 className="h-4 w-4 mr-2" />
              Clear All
            </Button>
          </div>
        </div>

        {/* Tabs */}
        <Tabs value={filter} onValueChange={(v) => setFilter(v as any)} className="w-full">
          <TabsList className="grid w-full max-w-md grid-cols-3">
            <TabsTrigger value="all">
              All ({notifications.length})
            </TabsTrigger>
            <TabsTrigger value="unread">
              Unread ({unreadCount})
            </TabsTrigger>
            <TabsTrigger value="urgent">
              Urgent ({urgentCount})
            </TabsTrigger>
          </TabsList>

          <TabsContent value={filter} className="mt-6">
            {filteredNotifications.length === 0 ? (
              <Card>
                <CardContent className="flex flex-col items-center justify-center py-12">
                  <Info className="h-12 w-12 text-muted-foreground mb-4" />
                  <p className="text-muted-foreground">
                    {filter === 'all' && 'No notifications yet'}
                    {filter === 'unread' && 'No unread notifications'}
                    {filter === 'urgent' && 'No urgent notifications'}
                  </p>
                </CardContent>
              </Card>
            ) : (
              <ScrollArea className="h-[600px] pr-4">
                <div className="space-y-4">
                  {filteredNotifications.map((notification) => (
                    <NotificationCard
                      key={notification.id}
                      notification={notification}
                      onMarkRead={markAsRead}
                      onMarkHandled={markAsHandled}
                      onClear={clearNotification}
                    />
                  ))}
                </div>
              </ScrollArea>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
};

interface NotificationCardProps {
  notification: PolicyAlert;
  onMarkRead: (id: string) => void;
  onMarkHandled: (id: string) => Promise<void>;
  onClear: (id: string) => void;
}

const NotificationCard: React.FC<NotificationCardProps> = ({
  notification,
  onMarkRead,
  onMarkHandled,
  onClear
}) => {
  const urgencyConfig = {
    URGENT: {
      icon: AlertCircle,
      color: 'text-red-600',
      bgColor: 'bg-red-50 border-red-200',
      badge: 'destructive'
    },
    MONITOR: {
      icon: AlertTriangle,
      color: 'text-yellow-600',
      bgColor: 'bg-yellow-50 border-yellow-200',
      badge: 'default'
    },
    FYI: {
      icon: Info,
      color: 'text-green-600',
      bgColor: 'bg-green-50 border-green-200',
      badge: 'secondary'
    }
  };

  const config = urgencyConfig[notification.type];
  const Icon = config.icon;

  return (
    <Card className={cn(
      "border-l-4 transition-all",
      config.bgColor,
      !notification.read && "shadow-md"
    )}>
      <CardHeader>
        <div className="flex items-start justify-between">
          <div className="flex items-start gap-3 flex-1">
            <Icon className={cn("h-5 w-5 mt-1", config.color)} />
            <div className="flex-1">
              <div className="flex items-center gap-2 mb-1">
                <Badge variant={config.badge as any}>{notification.type}</Badge>
                <Badge variant="outline">{notification.category.replace(/_/g, ' ')}</Badge>
                {!notification.read && (
                  <Badge variant="default" className="bg-blue-500">NEW</Badge>
                )}
              </div>
              <CardTitle className="text-lg">{notification.title}</CardTitle>
              <CardDescription className="mt-1 flex items-center gap-2 text-xs">
                <Calendar className="h-3 w-3" />
                {format(new Date(notification.created_at), 'PPp')}
                {notification.deadline && (
                  <>
                    <span className="mx-1">•</span>
                    <span className="text-red-600 font-medium">
                      Due: {format(new Date(notification.deadline), 'PP')}
                    </span>
                  </>
                )}
              </CardDescription>
            </div>
          </div>
        </div>
      </CardHeader>

      <CardContent className="space-y-4">
        <p className="text-sm text-foreground">{notification.summary}</p>

        {notification.impact && (
          <div className="bg-background/50 p-3 rounded-md border">
            <p className="text-sm font-medium mb-1">Impact:</p>
            <p className="text-sm text-muted-foreground">{notification.impact}</p>
          </div>
        )}

        {notification.actions && notification.actions.length > 0 && (
          <div className="bg-background/50 p-3 rounded-md border">
            <p className="text-sm font-medium mb-2">Actions Required:</p>
            <ul className="list-disc list-inside space-y-1">
              {notification.actions.map((action, i) => (
                <li key={i} className="text-sm text-muted-foreground">{action}</li>
              ))}
            </ul>
          </div>
        )}

        <Separator />

        <div className="flex items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            {!notification.read && (
              <Button
                onClick={() => onMarkRead(notification.id)}
                variant="outline"
                size="sm"
              >
                <Eye className="h-4 w-4 mr-2" />
                Mark Read
              </Button>
            )}

            {!notification.handled && (
              <Button
                onClick={() => onMarkHandled(notification.id)}
                variant="default"
                size="sm"
              >
                <CheckCircle className="h-4 w-4 mr-2" />
                Mark Handled
              </Button>
            )}

            {notification.source_url && (
              <Button
                onClick={() => window.open(notification.source_url, '_blank')}
                variant="outline"
                size="sm"
              >
                <ExternalLink className="h-4 w-4 mr-2" />
                Source
              </Button>
            )}
          </div>

          <Button
            onClick={() => onClear(notification.id)}
            variant="ghost"
            size="sm"
          >
            <Trash2 className="h-4 w-4" />
          </Button>
        </div>
      </CardContent>
    </Card>
  );
};

export default Notifications;
