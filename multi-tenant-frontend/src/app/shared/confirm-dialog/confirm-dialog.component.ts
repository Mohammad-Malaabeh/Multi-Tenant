import { Component, Inject } from '@angular/core';
import { MatDialogModule } from '@angular/material/dialog';
import { MatButtonModule } from '@angular/material/button';
import { MAT_DIALOG_DATA, MatDialogRef } from '@angular/material/dialog';

export interface ConfirmDialogData {
  title: string;
  message: string;
  confirmText: string;
  cancelText: string;
  confirmColor?: 'primary' | 'danger' | 'warning' | 'success';
  cancelColor?: 'default' | 'primary';
}

@Component({
  selector: 'app-confirm-dialog',
  standalone: true,
  imports: [MatDialogModule, MatButtonModule],
  template: `
    <div class="confirm-dialog">
      <div class="dialog-header">
        <h2 mat-dialog-title class="dialog-title">{{ data.title }}</h2>
      </div>
      <mat-dialog-content class="dialog-content">
        <p class="dialog-message">{{ data.message }}</p>
      </mat-dialog-content>
      <mat-dialog-actions align="end" class="dialog-actions">
        <button mat-button 
                [class]="'cancel-btn cancel-' + (data.cancelColor || 'default')" 
                [mat-dialog-close]="false">{{ data.cancelText }}</button>
        <button mat-raised-button 
                [class]="'confirm-btn confirm-' + (data.confirmColor || 'danger')" 
                [mat-dialog-close]="true">{{ data.confirmText }}</button>
      </mat-dialog-actions>
    </div>
  `,
  styles: [`
    .confirm-dialog {
      min-width: 400px;
      max-width: 500px;
    }
    
    .dialog-header {
      padding: 24px 24px 0 24px;
      border-bottom: 1px solid #e5e7eb;
      margin-bottom: 16px;
    }
    
    .dialog-title {
      color: #1a202c !important;
      font-weight: 600 !important;
      font-size: 1.25rem !important;
      margin: 0 !important;
    }
    
    .dialog-content {
      padding: 0 24px 24px 24px !important;
      color: #4a5568 !important;
    }
    
    .dialog-message {
      font-size: 1rem;
      line-height: 1.5;
      margin: 0;
    }
    
    .dialog-actions {
      padding: 16px 24px 24px 24px !important;
      gap: 12px !important;
      border-top: 1px solid #e5e7eb;
      margin-top: 16px;
    }
    
    .cancel-btn {
      background-color: #f3f4f6 !important;
      color: #374151 !important;
      border: 1px solid #d1d5db !important;
      border-radius: 8px !important;
      font-weight: 500 !important;
      padding: 8px 16px !important;
      transition: all 0.15s ease-in-out !important;
    }
    
    .cancel-btn:hover {
      background-color: #e5e7eb !important;
      border-color: #9ca3af !important;
    }
    
    .cancel-primary {
      background-color: #dbeafe !important;
      color: #1e40af !important;
      border: 1px solid #93c5fd !important;
    }
    
    .cancel-primary:hover {
      background-color: #bfdbfe !important;
      border-color: #60a5fa !important;
    }
    
    .confirm-btn {
      background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%) !important;
      color: white !important;
      border-radius: 8px !important;
      font-weight: 500 !important;
      padding: 8px 16px !important;
      box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05) !important;
      transition: all 0.15s ease-in-out !important;
    }
    
    .confirm-btn:hover {
      background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%) !important;
      box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06) !important;
      transform: translateY(-1px) !important;
    }
    
    .confirm-primary {
      background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
      color: white !important;
    }
    
    .confirm-primary:hover {
      background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
      box-shadow: 0 4px 6px -1px rgba(59, 130, 246, 0.3), 0 2px 4px -1px rgba(59, 130, 246, 0.2) !important;
      transform: translateY(-1px) !important;
    }
    
    .confirm-warning {
      background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%) !important;
      color: white !important;
    }
    
    .confirm-warning:hover {
      background: linear-gradient(135deg, #d97706 0%, #b45309 100%) !important;
      box-shadow: 0 4px 6px -1px rgba(245, 158, 11, 0.3), 0 2px 4px -1px rgba(245, 158, 11, 0.2) !important;
      transform: translateY(-1px) !important;
    }
    
    .confirm-success {
      background: linear-gradient(135deg, #10b981 0%, #059669 100%) !important;
      color: white !important;
    }
    
    .confirm-success:hover {
      background: linear-gradient(135deg, #059669 0%, #047857 100%) !important;
      box-shadow: 0 4px 6px -1px rgba(16, 185, 129, 0.3), 0 2px 4px -1px rgba(16, 185, 129, 0.2) !important;
      transform: translateY(-1px) !important;
    }
  `]
})
export class ConfirmDialogComponent {
  constructor(
    public dialogRef: MatDialogRef<ConfirmDialogComponent>,
    @Inject(MAT_DIALOG_DATA) public data: ConfirmDialogData
  ) {}
}
