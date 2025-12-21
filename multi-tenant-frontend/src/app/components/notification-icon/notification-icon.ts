import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { RouterLink } from '@angular/router';
import { NotificationService } from '../../services/notification';

@Component({
    selector: 'app-notification-icon',
    standalone: true,
    imports: [CommonModule, RouterLink],
    templateUrl: './notification-icon.html',
    styleUrl: './notification-icon.scss'
})
export class NotificationIcon implements OnInit {
    notifications: any[] = [];
    unreadCount: number = 0;
    showDropdown: boolean = false;

    constructor(private notificationService: NotificationService) {}

    ngOnInit() {
        this.loadNotifications();
        this.loadUnreadCount();
    }

    loadNotifications() {
        this.notificationService.getNotifications().subscribe({
            next: (notifications) => {
                this.notifications = notifications;
            },
            error: (err) => {
                console.error('Error loading notifications:', err);
            }
        });
    }

    loadUnreadCount() {
        this.notificationService.getUnreadCount().subscribe({
            next: (response) => {
                this.unreadCount = response.unread_count;
            },
            error: (err) => {
                console.error('Error loading unread count:', err);
            }
        });
    }

    markAsRead(notificationId: string) {
        this.notificationService.markAsRead(notificationId).subscribe({
            next: () => {
                this.loadNotifications();
                this.loadUnreadCount();
            },
            error: (err) => {
                console.error('Error marking notification as read:', err);
            }
        });
    }

    markAllAsRead() {
        this.notificationService.markAllAsRead().subscribe({
            next: () => {
                this.loadNotifications();
                this.loadUnreadCount();
            },
            error: (err) => {
                console.error('Error marking all notifications as read:', err);
            }
        });
    }

    toggleDropdown() {
        this.showDropdown = !this.showDropdown;
    }

    closeDropdown() {
        this.showDropdown = false;
    }
}
