import { Injectable } from '@angular/core';
import { environment } from '../../environments/environment';

@Injectable({
  providedIn: 'root',
})
export class Api {
  public static readonly API_BASE_URL = environment.apiUrl;
}
