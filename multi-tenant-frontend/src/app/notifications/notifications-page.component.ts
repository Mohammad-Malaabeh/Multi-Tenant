import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { NotificationService, Notification } from '../services/notification';

@Component({
  selector: 'app-notifications-page',
  imports: [CommonModule, RouterModule],
  templateUrl: './notifications-page.component.html',
  styleUrl: './notifications-page.component.scss'
})
export class NotificationsPageComponent implements OnInit {
  notifications: Notification[] = [];
  isLoading = false;
  unreadCount = 0;

  constructor(private notificationService: NotificationService) {}

  ngOnInit() {
    this.loadNotifications();
  }

  loadNotifications() {
    this.isLoading = true;
    this.notificationService.getNotifications().subscribe({
      next: (notifications) => {
        this.notifications = notifications;
        this.unreadCount = notifications.filter(n => !n.is_read).length;
        this.isLoading = false;
      },
      error: (err) => {
        console.error('Failed to load notifications', err);
        this.isLoading = false;
      }
    });
  }

  markAsRead(notificationId: string) {
    this.notificationService.markAsRead(notificationId).subscribe({
      next: () => {
        // Refresh notifications after marking as read
        this.loadNotifications();
      },
      error: (err) => console.error('Failed to mark notification as read', err)
    });
  }

  markAllAsRead() {
    this.notificationService.markAllAsRead().subscribe({
      next: () => {
        // Refresh notifications after marking all as read
        this.loadNotifications();
      },
      error: (err) => console.error('Failed to mark all notifications as read', err)
    });
  }

  getNotificationIcon(type: string): string {
    return this.notificationService.getNotificationIcon(type);
  }

  getNotificationTypeLabel(type: string): string {
    return this.notificationService.getNotificationTypeLabel(type);
  }

  formatRelativeTime(dateString: string): string {
    return this.notificationService.formatRelativeTime(dateString);
  }

  // Get action link based on notification type and metadata
  getNotificationLink(notification: Notification): string[] | null {
    switch (notification.notification_type) {
      case 'org_join_request':
        if (notification.metadata?.organization_slug) {
          return ['/organizations', notification.metadata.organization_slug, 'join-requests'];
        }
        break;
      case 'task_assigned':
      case 'task_updated':
        if (notification.metadata?.task_id) {
          return ['/tasks', notification.metadata.task_id];
        }
        break;
      case 'comment_added':
        if (notification.metadata?.task_id) {
          return ['/tasks', notification.metadata.task_id];
        }
        break;
      case 'project_updated':
        if (notification.metadata?.project_id) {
          return ['/projects', notification.metadata.project_id];
        }
        break;
      default:
        return ['/notifications'];
    }
    return null;
  }

  // Handle click on notification item
  onNotificationClick(notification: Notification) {
    if (!notification.is_read) {
      this.markAsRead(notification.id);
    }
  }
}
