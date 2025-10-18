/**
 * Popup UI для FactChecker расширения
 */

import { ExtensionSettings } from '../types';

class FactCheckerPopup {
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
    const statusElement = document.getElementById('status') as HTMLElement;
    const enableToggle = document.getElementById('enableToggle') as HTMLInputElement;
    const settingsBtn = document.getElementById('settingsBtn') as HTMLButtonElement;
    const aboutBtn = document.getElementById('aboutBtn') as HTMLButtonElement;

    if (this.settings) {
      statusElement.textContent = this.settings.enabled ? 'Включен' : 'Отключен';
      statusElement.className = this.settings.enabled ? 'status enabled' : 'status disabled';
      enableToggle.checked = this.settings.enabled;
    }
  }

  private setupEventListeners() {
    const enableToggle = document.getElementById('enableToggle') as HTMLInputElement;
    const settingsBtn = document.getElementById('settingsBtn') as HTMLButtonElement;
    const aboutBtn = document.getElementById('aboutBtn') as HTMLButtonElement;

    enableToggle.addEventListener('change', this.handleToggle.bind(this));
    settingsBtn.addEventListener('click', this.openSettings.bind(this));
    aboutBtn.addEventListener('click', this.showAbout.bind(this));
  }

  private async handleToggle(event: Event) {
    const enabled = (event.target as HTMLInputElement).checked;
    
    await chrome.storage.local.set({ enabled });
    
    if (this.settings) {
      this.settings.enabled = enabled;
    }
    
    this.setupUI();
  }

  private openSettings() {
    chrome.runtime.openOptionsPage();
  }

  private showAbout() {
    const aboutContent = document.getElementById('aboutContent') as HTMLElement;
    aboutContent.style.display = aboutContent.style.display === 'block' ? 'none' : 'block';
  }
}

// Инициализация при загрузке DOM
document.addEventListener('DOMContentLoaded', () => {
  new FactCheckerPopup();
});
