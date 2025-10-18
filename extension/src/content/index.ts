/**
 * Content Script для FactChecker расширения
 * Обрабатывает выделение текста и показывает результаты
 */

import { EvaluationResponse } from '../types';

class FactCheckerContent {
  private isProcessing = false;
  private currentSelection: string = '';
  private uiContainer: HTMLDivElement | null = null;

  constructor() {
    this.init();
  }

  private init() {
    // Слушаем выделение текста
    document.addEventListener('mouseup', this.handleTextSelection.bind(this));
    document.addEventListener('keyup', this.handleTextSelection.bind(this));
    
    // Слушаем сообщения от background script
    chrome.runtime.onMessage.addListener(this.handleMessage.bind(this));
    
    console.log('FactChecker content script загружен');
  }

  private async handleTextSelection() {
    const selection = window.getSelection();
    const selectedText = selection?.toString().trim();
    
    console.log('FactChecker: Text selection detected:', selectedText?.length, 'characters');
    
    // Игнорируем события если мы обрабатываем клик
    if (this.isProcessing) {
      console.log('FactChecker: Ignoring text selection - processing in progress');
      return;
    }

    if (!selectedText || selectedText.length < 10) {
      console.log('FactChecker: Text too short or empty, hiding UI');
      this.hideUI();
      return;
    }
    
    // Проверяем что это новый выделенный текст
    if (selectedText === this.currentSelection && this.uiContainer && document.contains(this.uiContainer)) {
      console.log('FactChecker: Same text selected, keeping existing UI');
      return;
    }
    
    // Если есть старый UI, убираем его
    if (this.uiContainer) {
      console.log('FactChecker: Removing old UI for new selection');
      this.hideUI();
    }
    
    console.log('FactChecker: Showing UI for text:', selectedText.substring(0, 50) + '...');
    this.currentSelection = selectedText;
    this.showSelectionUI();
  }

  private handleMessage(message: any, sender: chrome.runtime.MessageSender, sendResponse: Function) {
    if (message.type === 'FACTCHECK_SELECTION') {
      this.evaluateText(message.text);
    }
  }

  private showSelectionUI() {
    if (this.uiContainer) {
      this.hideUI();
    }

    const selection = window.getSelection();
    if (!selection?.rangeCount) return;

    const range = selection.getRangeAt(0);
    const rect = range.getBoundingClientRect();

    this.uiContainer = document.createElement('div');
    this.uiContainer.className = 'factchecker-selection-ui';
    this.uiContainer.innerHTML = `
      <div class="factchecker-tooltip">
        <button class="factchecker-btn" data-action="check" style="
          background: #1a73e8 !important; 
          color: white !important; 
          border: none !important; 
          padding: 8px 12px !important; 
          border-radius: 4px !important; 
          cursor: pointer !important; 
          font-size: 12px !important;
          margin-right: 8px !important;
          pointer-events: auto !important;
        ">
          📊 Проверить факты
        </button>
        <button class="factchecker-btn" data-action="close" style="
          background: #5f6368 !important; 
          color: white !important; 
          border: none !important; 
          padding: 6px 8px !important; 
          border-radius: 4px !important; 
          cursor: pointer !important; 
          font-size: 12px !important;
          pointer-events: auto !important;
        ">
          ✕
        </button>
      </div>
    `;

    // Позиционируем UI
    this.uiContainer.style.cssText = `
      position: fixed !important;
      top: ${rect.bottom + window.scrollY + 5}px !important;
      left: ${rect.left + window.scrollX}px !important;
      z-index: 2147483647 !important;
      background: white !important;
      border: 2px solid #1a73e8 !important;
      border-radius: 8px !important;
      box-shadow: 0 4px 20px rgba(0,0,0,0.3) !important;
      padding: 12px !important;
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
      font-size: 14px !important;
      color: #202124 !important;
      width: auto !important;
      height: auto !important;
      display: block !important;
      visibility: visible !important;
      opacity: 1 !important;
    `;

    document.body.appendChild(this.uiContainer);
    console.log('FactChecker: UI container added to DOM');

    // Обработчики событий с дополнительными проверками
    this.uiContainer.addEventListener('click', this.handleUIClick.bind(this), { passive: false });
    this.uiContainer.addEventListener('mousedown', (e) => {
      console.log('FactChecker: Mouse down on UI container');
      e.preventDefault();
      e.stopPropagation();
    }, { passive: false });
    
    // Проверяем что кнопки доступны
    const buttons = this.uiContainer.querySelectorAll('.factchecker-btn');
    console.log('FactChecker: Found buttons:', buttons.length);
    
    // Добавляем обработчики непосредственно на кнопки
    buttons.forEach((button, index) => {
      console.log('FactChecker: Adding click handler to button', index);
      button.addEventListener('click', (e) => {
        console.log('FactChecker: Direct button click detected!', e.target);
        this.handleUIClick(e);
      }, { passive: false });
    });
  }

  private async handleUIClick(event: Event) {
    console.log('FactChecker: UI click handler called');
    
    event.preventDefault();
    event.stopPropagation();
    
    const target = event.target as HTMLElement;
    const action = target.getAttribute('data-action');

    console.log('FactChecker: Button clicked, action:', action, 'target:', target.tagName);

    if (action === 'check') {
      console.log('FactChecker: Starting evaluation for text:', this.currentSelection?.substring(0, 50) + '...');
      await this.evaluateText(this.currentSelection);
    } else if (action === 'close') {
      console.log('FactChecker: Closing UI');
      this.hideUI();
    } else {
      console.log('FactChecker: Unknown action or no action attribute');
    }
  }

  private async evaluateText(text: string) {
    if (this.isProcessing) {
      console.log('FactChecker: Already processing, skipping...');
      return;
    }

    if (!text || text.trim().length === 0) {
      console.log('FactChecker: No text to evaluate');
      this.showErrorUI('Нет текста для проверки');
      return;
    }

    console.log('FactChecker: Starting evaluation process...');
    this.isProcessing = true;
    this.showLoadingUI();

    try {
      console.log('FactChecker: Sending message to background script...');
      const response = await chrome.runtime.sendMessage({
        type: 'EVALUATE_TEXT',
        data: {
          text: text,
          lang: 'ru',
          max_claims: 5
        }
      });

      console.log('FactChecker: Received response:', response);

      if (response && response.success) {
        console.log('FactChecker: Showing results UI');
        this.showResultsUI(response.data);
      } else {
        console.log('FactChecker: Showing error UI:', response?.error);
        this.showErrorUI(response?.error || 'Неизвестная ошибка');
      }
    } catch (error) {
      console.error('FactChecker: Error during evaluation:', error);
      this.showErrorUI('Ошибка соединения с сервером: ' + error);
    } finally {
      console.log('FactChecker: Evaluation completed, clearing processing flag');
      this.isProcessing = false;
    }
  }

  private showLoadingUI() {
    if (!this.uiContainer) return;

    this.uiContainer.innerHTML = `
      <div class="factchecker-loading">
        <div class="spinner">⏳</div>
        Проверяем факты...
      </div>
    `;
  }

  private showResultsUI(results: EvaluationResponse) {
    if (!this.uiContainer) return;

    const confidenceColor = {
      high: '#4CAF50',
      medium: '#FF9800', 
      low: '#F44336'
    }[results.confidence];

    const confidenceText = {
      high: 'Высокая достоверность',
      medium: 'Средняя достоверность',
      low: 'Низкая достоверность'
    }[results.confidence];

    let claimsHtml = '';
    results.claims.slice(0, 3).forEach(claim => {
      const statusIcon = {
        supported: '✅',
        weak: '❓',
        refuted: '❌',
        not_found: '❓'
      }[claim.status];

      claimsHtml += `
        <div class="claim">
          <div class="claim-text">${statusIcon} ${claim.text}</div>
          ${claim.evidence.length > 0 ? `
            <div class="claim-evidence">
              ${claim.evidence.slice(0, 1).map(ev => 
                `<a href="${ev.url}" class="evidence-link" data-url="${ev.url}">📖 Источник</a>`
              ).join('')}
            </div>
          ` : ''}
        </div>
      `;
    });

    this.uiContainer.innerHTML = `
      <div class="factchecker-results">
        <div class="confidence" style="color: ${confidenceColor}">
          <strong>${confidenceText}</strong>
        </div>
        <div class="claims">
          ${claimsHtml}
        </div>
        <div class="actions">
          <button class="factchecker-btn" data-action="close">Закрыть</button>
        </div>
      </div>
    `;

    // Стили для результатов
    this.uiContainer.style.cssText += `
      max-width: 400px;
      max-height: 300px;
      overflow-y: auto;
    `;

    // Добавляем обработчик для кнопки закрытия
    const closeButton = this.uiContainer.querySelector('[data-action="close"]');
    if (closeButton) {
      closeButton.addEventListener('click', (e) => {
        console.log('FactChecker: Close button clicked from results');
        this.hideUI();
      });
    }

    // Добавляем обработчики для ссылок источников
    const sourceLinks = this.uiContainer.querySelectorAll('.evidence-link');
    sourceLinks.forEach(link => {
      link.addEventListener('click', (e) => {
        e.preventDefault();
        const url = (e.target as HTMLElement).getAttribute('data-url');
        if (url) {
          console.log('FactChecker: Opening source link:', url);
          this.openSourceLink(url);
        }
      });
    });
  }

  private showErrorUI(error: string) {
    if (!this.uiContainer) return;

    this.uiContainer.innerHTML = `
      <div class="factchecker-error">
        <div style="color: #F44336">❌ Ошибка: ${error}</div>
        <button class="factchecker-btn" data-action="close">Закрыть</button>
      </div>
    `;
  }

  private openSourceLink(url: string) {
    try {
      // Пытаемся открыть через расширение API
      chrome.runtime.sendMessage({
        type: 'OPEN_TAB',
        url: url
      }).catch(() => {
        // Fallback: открываем обычным способом
        window.open(url, '_blank', 'noopener,noreferrer');
      });
    } catch (error) {
      console.log('FactChecker: Failed to open via extension, using fallback');
      // Последний fallback: прямое открытие
      window.open(url, '_blank', 'noopener,noreferrer');
    }
  }

  private hideUI() {
    if (this.uiContainer) {
      console.log('FactChecker: Removing UI container');
      this.uiContainer.remove();
      this.uiContainer = null;
    }
    // Сбрасываем все флаги при скрытии UI
    this.isProcessing = false;
    this.currentSelection = '';
    console.log('FactChecker: UI hidden, ready for new selection');
  }
}

// Инициализация
new FactCheckerContent();
