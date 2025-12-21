import { Injectable } from '@angular/core';
import { ApiService } from './api.service';
import { BehaviorSubject, Observable, interval } from 'rxjs';
import { switchMap, startWith } from 'rxjs/operators';

export interface Notification {
  id: string;
  notification_type: string;
  title: string;
  message: string;
  is_read: boolean;
  read_at?: string;
  created_at: string;
  metadata?: any;
}

@Injectable({
  providedIn: 'root'
})
export class NotificationService {
  private notificationsSubject = new BehaviorSubject<Notification[]>([]);
  private unreadCountSubject = new BehaviorSubject<number>(0);
  
  notifications$ = this.notificationsSubject.asObservable();
  unreadCount$ = this.unreadCountSubject.asObservable();

  constructor(private apiService: ApiService) {
    // Auto-refresh notifications every 30 seconds
    interval(30000).pipe(
      startWith(0),
      switchMap(() => this.loadNotifications())
    ).subscribe();
  }

  loadNotifications(): Observable<Notification[]> {
    return this.apiService.get<Notification[]>('/notifications/').pipe(
      switchMap((notifications: Notification[]) => {
        this.notificationsSubject.next(notifications);
        this.updateUnreadCount(notifications);
        return [notifications];
      })
    );
  }

  getNotifications(): Observable<Notification[]> {
    return this.loadNotifications();
  }

  markAsRead(notificationId: string): Observable<any> {
    return this.apiService.post<any>(`/notifications/${notificationId}/mark-read/`, {}).pipe(
      switchMap(() => this.loadNotifications())
    );
  }

  markAllAsRead(): Observable<any> {
    return this.apiService.post<any>('/notifications/mark-all-read/', {}).pipe(
      switchMap(() => this.loadNotifications())
    );
  }

  getUnreadCount(): Observable<{ unread_count: number }> {
    return this.apiService.get<{ unread_count: number }>('/notifications/unread-count/').pipe(
      switchMap((response: { unread_count: number }) => {
        this.unreadCountSubject.next(response.unread_count);
        return [response];
      })
    );
  }

  private updateUnreadCount(notifications: Notification[]): void {
    const unreadCount = notifications.filter(n => !n.is_read).length;
    this.unreadCountSubject.next(unreadCount);
  }

  // Helper method to format notification type for display
  getNotificationTypeLabel(type: string): string {
    const typeLabels: { [key: string]: string } = {
      'task_assigned': 'Task Assigned',
      'task_updated': 'Task Updated',
      'comment_added': 'Comment Added',
      'project_updated': 'Project Updated',
      'system_announcement': 'System Announcement',
      'user_mentioned': 'User Mentioned',
      'org_join_request': 'Join Request',
      'org_join_approved': 'Join Approved',
      'org_join_rejected': 'Join Rejected'
    };
    return typeLabels[type] || type;
  }

  // Helper method to get notification icon
  getNotificationIcon(type: string): string {
    const iconMap: { [key: string]: string } = {
      'task_assigned': 'bi bi-clipboard-check',
      'task_updated': 'bi bi-pencil-square',
      'comment_added': 'bi bi-chat-dots',
      'project_updated': 'bi bi-folder',
      'system_announcement': 'bi bi-megaphone',
      'user_mentioned': 'bi bi-at',
      'org_join_request': 'bi bi-person-plus',
      'org_join_approved': 'bi bi-check-circle',
      'org_join_rejected': 'bi bi-x-circle'
    };
    return iconMap[type] || 'bi bi-bell';
  }

  // Helper method to format relative time
  formatRelativeTime(dateString: string): string {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'just now';
    if (diffMins < 60) return `${diffMins} minute${diffMins > 1 ? 's' : ''} ago`;
    if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
    if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;
    
    return date.toLocaleDateString();
  }
}
