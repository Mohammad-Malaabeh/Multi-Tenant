import { Component, OnInit, OnDestroy } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterModule } from '@angular/router';
import { NotificationService, Notification } from '../../services/notification';
import { ClickOutsideDirective } from '../../shared/click-outside.directive';
import { Subscription } from 'rxjs';

@Component({
  selector: 'app-notifications',
  imports: [CommonModule, RouterModule, ClickOutsideDirective],
  templateUrl: './notifications.component.html',
  styleUrl: './notifications.component.scss'
})
export class NotificationsComponent implements OnInit, OnDestroy {
  notifications: Notification[] = [];
  unreadCount = 0;
  isLoading = false;
  showDropdown = false;
  
  private notificationsSubscription: Subscription | undefined;
  private unreadCountSubscription: Subscription | undefined;

  constructor(private notificationService: NotificationService) {}

  ngOnInit() {
    this.notificationsSubscription = this.notificationService.notifications$.subscribe(
      notifications => {
        this.notifications = notifications;
      }
    );

    this.unreadCountSubscription = this.notificationService.unreadCount$.subscribe(
      count => {
        this.unreadCount = count;
      }
    );

    // Initial load
    this.loadNotifications();
  }

  ngOnDestroy() {
    if (this.notificationsSubscription) {
      this.notificationsSubscription.unsubscribe();
    }
    if (this.unreadCountSubscription) {
      this.unreadCountSubscription.unsubscribe();
    }
  }

  loadNotifications() {
    this.isLoading = true;
    this.notificationService.getNotifications().subscribe({
      next: () => {
        this.isLoading = false;
      },
      error: (err) => {
        console.error('Failed to load notifications', err);
        this.isLoading = false;
      }
    });
  }

  markAsRead(notificationId: string, event?: Event) {
    if (event) {
      event.stopPropagation();
    }
    
    this.notificationService.markAsRead(notificationId).subscribe({
      error: (err) => console.error('Failed to mark notification as read', err)
    });
  }

  markAllAsRead() {
    this.notificationService.markAllAsRead().subscribe({
      error: (err) => console.error('Failed to mark all notifications as read', err)
    });
  }

  toggleDropdown(event: Event) {
    event.stopPropagation();
    this.showDropdown = !this.showDropdown;
    
    if (this.showDropdown) {
      // Load fresh notifications when opening dropdown
      this.loadNotifications();
    }
  }

  closeDropdown() {
    this.showDropdown = false;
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

  // Handle click on notification item
  onNotificationClick(notification: Notification) {
    if (!notification.is_read) {
      this.markAsRead(notification.id);
    }
    this.closeDropdown();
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
}
