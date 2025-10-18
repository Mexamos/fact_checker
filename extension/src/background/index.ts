/**
 * Background Service Worker для FactChecker расширения
 */

import { EvaluationRequest, EvaluationResponse, ExtensionSettings } from '../types';

// Настройки по умолчанию
const DEFAULT_SETTINGS: ExtensionSettings = {
  apiUrl: 'http://localhost:8000',
  enabled: true,
  maxClaims: 7,
  showSources: true,
  enableCaching: true
};

// Инициализация при установке расширения
chrome.runtime.onInstalled.addListener(async () => {
  console.log('FactChecker расширение установлено');
  
  // Устанавливаем настройки по умолчанию
  await chrome.storage.local.set(DEFAULT_SETTINGS);
});

// Обработка сообщений от content script
chrome.runtime.onMessage.addListener((message, sender, sendResponse) => {
  console.log('FactChecker Background: Received message:', message);
  
  if (message.type === 'EVALUATE_TEXT') {
    console.log('FactChecker Background: Processing EVALUATE_TEXT request...');
    
    handleTextEvaluation(message.data)
      .then(response => {
        console.log('FactChecker Background: Evaluation successful:', response);
        sendResponse({ success: true, data: response });
      })
      .catch(error => {
        console.error('FactChecker Background: Evaluation failed:', error);
        sendResponse({ success: false, error: error.message });
      });
    
    return true; // Асинхронный ответ
  } else if (message.type === 'OPEN_TAB') {
    console.log('FactChecker Background: Opening tab:', message.url);
    
    chrome.tabs.create({ url: message.url })
      .then(() => {
        console.log('FactChecker Background: Tab opened successfully');
        sendResponse({ success: true });
      })
      .catch(error => {
        console.error('FactChecker Background: Failed to open tab:', error);
        sendResponse({ success: false, error: error.message });
      });
    
    return true; // Асинхронный ответ
  } else {
    console.log('FactChecker Background: Unknown message type:', message.type);
  }
});

/**
 * Отправляет текст на оценку в SAFE API
 */
async function handleTextEvaluation(request: EvaluationRequest): Promise<EvaluationResponse> {
  console.log('FactChecker Background: Getting settings...');
  const settings = await getSettings();
  console.log('FactChecker Background: Settings loaded:', settings);
  
  if (!settings.enabled) {
    throw new Error('FactChecker отключен в настройках');
  }

  const apiUrl = `${settings.apiUrl}/safe/eval`;
  const requestBody = {
    text: request.text,
    lang: request.lang || 'ru',
    max_claims: Math.min(request.max_claims || settings.maxClaims, 20)
  };
  
  console.log('FactChecker Background: Making API request to:', apiUrl);
  console.log('FactChecker Background: Request body:', requestBody);

  const response = await fetch(apiUrl, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(requestBody)
  });

  console.log('FactChecker Background: API response status:', response.status);

  if (!response.ok) {
    const errorText = await response.text();
    console.error('FactChecker Background: API error response:', errorText);
    throw new Error(`API ошибка: ${response.status} - ${errorText}`);
  }

  const result = await response.json();
  console.log('FactChecker Background: API response data:', result);
  return result;
}

/**
 * Получает настройки из storage
 */
async function getSettings(): Promise<ExtensionSettings> {
  const result = await chrome.storage.local.get(Object.keys(DEFAULT_SETTINGS));
  return { ...DEFAULT_SETTINGS, ...result };
}

// Контекстное меню (опционально)
chrome.contextMenus?.onClicked.addListener((info, tab) => {
  if (info.menuItemId === 'factcheck-selection' && info.selectionText && tab?.id) {
    chrome.tabs.sendMessage(tab.id, {
      type: 'FACTCHECK_SELECTION',
      text: info.selectionText
    });
  }
});

// Создание контекстного меню при запуске
chrome.runtime.onStartup.addListener(createContextMenu);
chrome.runtime.onInstalled.addListener(createContextMenu);

function createContextMenu() {
  chrome.contextMenus?.create({
    id: 'factcheck-selection',
    title: 'Проверить достоверность',
    contexts: ['selection']
  });
}
