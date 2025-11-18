import React, { createContext, useContext, useEffect, useState, useRef, ReactNode } from 'react';
import { toast } from 'sonner';

export interface PolicyAlert {
  id: string;
  type: 'URGENT' | 'MONITOR' | 'FYI';
  title: string;
  summary: string;
  impact?: string;
  actions?: string[];
  category: string;
  deadline?: string;
  source_url?: string;
  handled: boolean;
  created_at: string;
  read?: boolean; // Client-side only
}

interface NotificationMessage {
  type: 'connection' | 'policy_alert' | 'alert_update' | 'system';
  data?: any;
  alert_id?: string;
  update_type?: string;
  timestamp: string;
  message?: string;
  status?: string;
}

interface NotificationContextType {
  notifications: PolicyAlert[];
  unreadCount: number;
  isConnected: boolean;
  markAsRead: (id: string) => void;
  markAllAsRead: () => void;
  markAsHandled: (id: string) => Promise<void>;
  clearNotification: (id: string) => void;
  clearAllNotifications: () => void;
}

const NotificationContext = createContext<NotificationContextType | undefined>(undefined);

const WS_URL = 'ws://localhost:8000/api/notifications/ws?client_id=frontend_staff';
const RECONNECT_INTERVAL = 5000;
const PING_INTERVAL = 30000;

export const NotificationProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [notifications, setNotifications] = useState<PolicyAlert[]>([]);
  const [isConnected, setIsConnected] = useState(false);
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const pingIntervalRef = useRef<NodeJS.Timeout | null>(null);

  // Load notifications from localStorage on mount
  useEffect(() => {
    const stored = localStorage.getItem('bha_notifications');
    if (stored) {
      try {
        const parsed = JSON.parse(stored);
        setNotifications(parsed);
      } catch (e) {
        console.error('Failed to load notifications from localStorage', e);
      }
    }
  }, []);

  // Save notifications to localStorage whenever they change
  useEffect(() => {
    localStorage.setItem('bha_notifications', JSON.stringify(notifications));
  }, [notifications]);

  const connectWebSocket = () => {
    try {
      console.log('Connecting to WebSocket:', WS_URL);
      const ws = new WebSocket(WS_URL);
      wsRef.current = ws;

      // Track if this is the initial load to avoid showing toasts for existing alerts
      let isInitialLoad = true;

      ws.onopen = () => {
        console.log('✅ WebSocket connected');
        setIsConnected(true);

        // After 2 seconds, mark initial load as complete
        setTimeout(() => {
          isInitialLoad = false;
        }, 2000);

        // Start ping/pong keepalive
        if (pingIntervalRef.current) {
          clearInterval(pingIntervalRef.current);
        }
        pingIntervalRef.current = setInterval(() => {
          if (ws.readyState === WebSocket.OPEN) {
            ws.send(JSON.stringify({
              type: 'ping',
              timestamp: new Date().toISOString()
            }));
          }
        }, PING_INTERVAL);
      };

      ws.onmessage = (event) => {
        try {
          const message: NotificationMessage = JSON.parse(event.data);

          if (message.type === 'connection') {
            console.log('Connection confirmed:', message.message);
          }
          else if (message.type === 'policy_alert') {
            const alert: PolicyAlert = {
              ...message.data,
              read: false
            };

            // Add to notifications list - deduplicate by ID
            setNotifications(prev => {
              const exists = prev.some(n => n.id === alert.id);
              if (exists) {
                return prev; // Already exists, don't add duplicate
              }
              return [alert, ...prev];
            });

            // Only show toast and sound for NEW alerts (not initial load)
            if (!isInitialLoad) {
              showAlertToast(alert);

              if (alert.type === 'URGENT') {
                playNotificationSound();
              }
            }

            console.log('🚨 Policy alert received:', alert.title, isInitialLoad ? '(initial load)' : '(new)');
          }
          else if (message.type === 'alert_update') {
            // Update existing notification
            setNotifications(prev => prev.map(n =>
              n.id === message.alert_id
                ? { ...n, ...message.data }
                : n
            ));
            console.log('✏️ Alert updated:', message.alert_id);
          }
          else if (message.type === 'pong') {
            // Keepalive response
          }
          else {
            console.log('📨 Message received:', message.type);
          }
        } catch (e) {
          console.error('Failed to parse WebSocket message:', e);
        }
      };

      ws.onerror = (error) => {
        console.error('❌ WebSocket error:', error);
      };

      ws.onclose = () => {
        console.log('🔌 WebSocket disconnected');
        setIsConnected(false);

        // Clear ping interval
        if (pingIntervalRef.current) {
          clearInterval(pingIntervalRef.current);
        }

        // Attempt to reconnect
        reconnectTimeoutRef.current = setTimeout(() => {
          console.log('🔄 Attempting to reconnect...');
          connectWebSocket();
        }, RECONNECT_INTERVAL);
      };

    } catch (e) {
      console.error('Failed to create WebSocket connection:', e);
    }
  };

  const showAlertToast = (alert: PolicyAlert) => {
    const urgencyConfig = {
      URGENT: { icon: '🔴', duration: 10000 },
      MONITOR: { icon: '🟡', duration: 6000 },
      FYI: { icon: '🟢', duration: 4000 }
    };

    const config = urgencyConfig[alert.type];

    toast(
      `${config.icon} ${alert.type}: ${alert.title}`,
      {
        description: alert.summary,
        duration: config.duration,
        action: {
          label: 'View',
          onClick: () => {
            window.location.href = '/notifications';
          }
        }
      }
    );
  };

  const playNotificationSound = () => {
    // Create a simple beep sound
    try {
      const audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
      const oscillator = audioContext.createOscillator();
      const gainNode = audioContext.createGain();

      oscillator.connect(gainNode);
      gainNode.connect(audioContext.destination);

      oscillator.frequency.value = 800;
      oscillator.type = 'sine';

      gainNode.gain.setValueAtTime(0.3, audioContext.currentTime);
      gainNode.gain.exponentialRampToValueAtTime(0.01, audioContext.currentTime + 0.5);

      oscillator.start(audioContext.currentTime);
      oscillator.stop(audioContext.currentTime + 0.5);
    } catch (e) {
      console.error('Failed to play notification sound:', e);
    }
  };

  const markAsRead = (id: string) => {
    setNotifications(prev => prev.map(n =>
      n.id === id ? { ...n, read: true } : n
    ));
  };

  const markAllAsRead = () => {
    setNotifications(prev => prev.map(n => ({ ...n, read: true })));
  };

  const markAsHandled = async (id: string) => {
    try {
      const response = await fetch(`http://localhost:8000/api/policy/alerts/${id}/handle`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
        },
      });

      if (!response.ok) {
        throw new Error(`Failed to mark as handled: ${response.statusText}`);
      }

      // Update local state
      setNotifications(prev => prev.map(n =>
        n.id === id ? { ...n, handled: true, read: true } : n
      ));

      console.log('✅ Alert marked as handled:', id);
    } catch (e) {
      console.error('Failed to mark as handled:', e);
      throw e;
    }
  };

  const clearNotification = (id: string) => {
    setNotifications(prev => prev.filter(n => n.id !== id));
  };

  const clearAllNotifications = () => {
    if (window.confirm('Are you sure you want to clear all notifications?')) {
      setNotifications([]);
    }
  };

  // Connect on mount, disconnect on unmount
  useEffect(() => {
    connectWebSocket();

    return () => {
      if (wsRef.current) {
        wsRef.current.close();
      }
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (pingIntervalRef.current) {
        clearInterval(pingIntervalRef.current);
      }
    };
  }, []);

  const unreadCount = notifications.filter(n => !n.read).length;

  return (
    <NotificationContext.Provider
      value={{
        notifications,
        unreadCount,
        isConnected,
        markAsRead,
        markAllAsRead,
        markAsHandled,
        clearNotification,
        clearAllNotifications
      }}
    >
      {children}
    </NotificationContext.Provider>
  );
};

export const useNotifications = () => {
  const context = useContext(NotificationContext);
  if (!context) {
    throw new Error('useNotifications must be used within NotificationProvider');
  }
  return context;
};
