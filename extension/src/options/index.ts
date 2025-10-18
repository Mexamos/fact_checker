/**
 * Options/Settings страница для FactChecker расширения
 */

import { ExtensionSettings } from '../types';

class FactCheckerOptions {
  private settings: ExtensionSettings | null = null;

  constructor() {
    this.init();
  }

  private async init() {
    await this.loadSettings();
    this.setupUI();
    this.setupEventListeners();
  }

  private async loadSettings() {
    const result = await chrome.storage.local.get([
      'apiUrl', 'enabled', 'maxClaims', 'showSources', 'enableCaching'
    ]);
    
    this.settings = {
      apiUrl: result.apiUrl || 'http://localhost:8000',
      enabled: result.enabled !== false,
      maxClaims: result.maxClaims || 7,
      showSources: result.showSources !== false,
      enableCaching: result.enableCaching !== false
    };
  }

  private setupUI() {
    if (!this.settings) return;

    (document.getElementById('apiUrl') as HTMLInputElement).value = this.settings.apiUrl;
    (document.getElementById('enabled') as HTMLInputElement).checked = this.settings.enabled;
    (document.getElementById('maxClaims') as HTMLInputElement).value = this.settings.maxClaims.toString();
    (document.getElementById('showSources') as HTMLInputElement).checked = this.settings.showSources;
    (document.getElementById('enableCaching') as HTMLInputElement).checked = this.settings.enableCaching;
  }

  private setupEventListeners() {
    const saveBtn = document.getElementById('saveBtn') as HTMLButtonElement;
    const resetBtn = document.getElementById('resetBtn') as HTMLButtonElement;
    const testBtn = document.getElementById('testBtn') as HTMLButtonElement;

    saveBtn.addEventListener('click', this.saveSettings.bind(this));
    resetBtn.addEventListener('click', this.resetSettings.bind(this));
    testBtn.addEventListener('click', this.testConnection.bind(this));
  }

  private async saveSettings() {
    const apiUrl = (document.getElementById('apiUrl') as HTMLInputElement).value;
    const enabled = (document.getElementById('enabled') as HTMLInputElement).checked;
    const maxClaims = parseInt((document.getElementById('maxClaims') as HTMLInputElement).value);
    const showSources = (document.getElementById('showSources') as HTMLInputElement).checked;
    const enableCaching = (document.getElementById('enableCaching') as HTMLInputElement).checked;

    const newSettings = {
      apiUrl,
      enabled,
      maxClaims,
      showSources,
      enableCaching
    };

    await chrome.storage.local.set(newSettings);
    this.settings = newSettings;
    
    this.showMessage('Настройки сохранены!', 'success');
  }

  private async resetSettings() {
    if (confirm('Сбросить все настройки к значениям по умолчанию?')) {
      const defaultSettings = {
        apiUrl: 'http://localhost:8000',
        enabled: true,
        maxClaims: 7,
        showSources: true,
        enableCaching: true
      };

      await chrome.storage.local.set(defaultSettings);
      this.settings = defaultSettings;
      this.setupUI();
      
      this.showMessage('Настройки сброшены!', 'info');
    }
  }

  private async testConnection() {
    const apiUrl = (document.getElementById('apiUrl') as HTMLInputElement).value;
    const testBtn = document.getElementById('testBtn') as HTMLButtonElement;
    
    testBtn.disabled = true;
    testBtn.textContent = 'Тестируем...';

    try {
      const response = await fetch(`${apiUrl}/health`);
      
      if (response.ok) {
        this.showMessage('Соединение успешно!', 'success');
      } else {
        this.showMessage(`Ошибка: ${response.status}`, 'error');
      }
    } catch (error) {
      this.showMessage('Не удается подключиться к серверу', 'error');
    } finally {
      testBtn.disabled = false;
      testBtn.textContent = '🔌 Проверить соединение';
    }
  }

  private showMessage(text: string, type: 'success' | 'error' | 'info') {
    const messageElement = document.getElementById('message') as HTMLElement;
    messageElement.textContent = text;
    messageElement.className = `message ${type}`;
    messageElement.style.display = 'block';

    setTimeout(() => {
      messageElement.style.display = 'none';
    }, 3000);
  }
}

// Инициализация при загрузке DOM
document.addEventListener('DOMContentLoaded', () => {
  new FactCheckerOptions();
});
