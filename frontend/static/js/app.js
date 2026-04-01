// VOX-HIRE Frontend JS - API, Auth, WS, Audio

// Base API URL
const API_BASE = '/api';
let currentUser = null;
let wsConnection = null;

// DOM Elements cache
const els = {};

// Auth utils
function getToken() {
  return localStorage.getItem('access_token');
}

function setToken(token) {
  localStorage.setItem('access_token', token);
}

function isAuthenticated() {
  const token = getToken();
  return token && !isTokenExpired(token);
}

function isTokenExpired(token) {
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    return payload.exp * 1000 < Date.now();
  } catch {
    return true;
  }
}

function checkAuthStatus() {
  if (isAuthenticated()) {
    showAuthenticatedUI();
    loadUserProfile();
  } else {
    showGuestUI();
  }
}

// API Helper
async function apiRequest(endpoint, options = {}) {
  showSpinner();
  try {
    const token = getToken();
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...(token && { Authorization: `Bearer ${token}` }),
        ...options.headers
      },
      ...options
    };
    
    const response = await fetch(`${API_BASE}${endpoint}`, config);
    
    if (response.status === 401) {
      logoutUser();
      return;
    }
    
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.message || 'Erreur API');
    }
    
    hideSpinner();
    return data;
  } catch (error) {
    hideSpinner();
    alert(error.message);
    throw error;
  }
}

// Auth Functions
async function loginUser() {
  const username = document.getElementById('login-username').value;
  const password = document.getElementById('login-password').value;
  
  if (!username || !password) return alert('Champs requis');
  
  try {
    const response = await fetch(`${API_BASE}/users/login/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ username, password })
    });
    
    const data = await response.json();
    if (response.ok) {
      setToken(data.access);
      checkAuthStatus();
      closeAuthModal();
      window.location.href = '/dashboard/';
    } else {
      alert(data.message || 'Erreur de connexion');
    }
  } catch (error) {
    alert('Erreur réseau');
  }
}

async function registerUser() {
  const username = document.getElementById('reg-username').value;
  const email = document.getElementById('reg-email').value;
  const phone = document.getElementById('reg-phone').value;
  const password = document.getElementById('reg-password').value;
  
  if (!username || !email || !password) return alert('Champs requis');
  
  try {
    const data = await apiRequest('/users/register/', {
      method: 'POST',
      body: JSON.stringify({ username, email, phone, password })
    });
    alert('Inscription réussie ! Connectez-vous.');
    toggleAuthForm();
  } catch (error) {
    // handled by apiRequest
  }
}

function logoutUser() {
  localStorage.removeItem('access_token');
  showGuestUI();
  window.location.href = '/';
}

// UI State
function showAuthenticatedUI() {
  document.getElementById('dashboard-link').classList.remove('hidden');
  document.getElementById('profile-link').classList.remove('hidden');
  document.getElementById('logout-btn').classList.remove('hidden');
  document.getElementById('mobile-dashboard').classList.remove('hidden');
  document.getElementById('mobile-profile').classList.remove('hidden');
  document.getElementById('mobile-logout').classList.remove('hidden');
  document.getElementById('user-icon').classList.add('text-lime-600');
}

function showGuestUI() {
  document.getElementById('dashboard-link').classList.add('hidden');
  document.getElementById('profile-link').classList.add('hidden');
  document.getElementById('logout-btn').classList.add('hidden');
  document.getElementById('mobile-dashboard').classList.add('hidden');
  document.getElementById('mobile-profile').classList.add('hidden');
  document.getElementById('mobile-logout').classList.add('hidden');
}

// Profile & Sessions
async function loadUserProfile() {
  try {
    const data = await apiRequest('/users/profile/');
    document.getElementById('user-name').textContent = data.username || data.email;
    document.getElementById('user-email').textContent = data.email;
  } catch {}
}

async function loadSessions() {
  try {
    const data = await apiRequest('/interviews/sessions/');
    const grid = document.getElementById('sessions-grid');
    const recent = document.getElementById('recent-sessions');
    
    // Recent sessions
    recent.innerHTML = data.results?.slice(0,3).map(session => `
      <div class="p-4 bg-lime-50 rounded-2xl border-lime-200 border">
        <div class="font-bold text-lg">${session.job_position}</div>
        <div class="text-sm text-gray-600">${new Date(session.created_at).toLocaleDateString('fr-FR')}</div>
        <div class="flex gap-2 mt-2">
          <span class="px-3 py-1 bg-lime-200 text-lime-800 text-xs rounded-full font-bold">${session.status}</span>
          ${session.feedback ? `<span class="px-3 py-1 bg-green-200 text-green-800 text-xs rounded-full font-bold">Feedback ✓</span>` : ''}
        </div>
      </div>
    `).join('') || '<p>Aucune session</p>';
    
    // Grid sessions
    grid.innerHTML += data.results?.map(session => `
      <div class="bg-white rounded-3xl p-8 shadow-lg border border-lime-100 hover:shadow-2xl transition-all group cursor-pointer ${session.status === 'completed' ? 'border-green-200 border-2' : ''}" onclick="startSession('${session.id}')">
        <div class="flex items-center justify-between mb-4">
          <h3 class="text-xl font-bold text-gray-900">${session.job_position}</h3>
          <span class="px-3 py-1 bg-lime-100 text-lime-800 text-sm rounded-full font-bold">${session.status}</span>
        </div>
        <p class="text-gray-600 mb-6">${session.questions_count || 0} questions</p>
        ${session.feedback ? `
          <div class="flex items-center gap-2 text-sm text-green-700 font-bold mb-4">
            <i class="fas fa-star"></i> Feedback disponible
          </div>
        ` : ''}
        <div class="flex gap-2">
          <button class="flex-1 bg-lime-600 text-white py-2 px-4 rounded-xl font-bold text-sm hover:bg-lime-700">Reprendre</button>
          <button class="flex-1 bg-gray-100 text-gray-700 py-2 px-4 rounded-xl font-bold text-sm hover:bg-gray-200">Feedback</button>
        </div>
      </div>
    `).join('') || '';
  } catch {}
}

async function createNewSession() {
  document.getElementById('new-session-modal').classList.remove('hidden');
}

async function startNewSession() {
  const jobPosition = document.getElementById('job-position').value;
  try {
    const data = await apiRequest('/interviews/sessions/', {
      method: 'POST',
      body: JSON.stringify({ job_position: jobPosition })
    });
    closeNewSessionModal();
    window.location.href = `/interview/${data.id}/`;
  } catch {}
}

async function uploadCV() {
  // File input trigger
  const input = document.createElement('input');
  input.type = 'file';
  input.accept = '.pdf,.docx';
  input.onchange = async (e) => {
    const formData = new FormData();
    formData.append('cv_file', e.target.files[0]);
    try {
      await apiRequest('/users/upload-cv/', {
        method: 'POST',
        body: formData,
        headers: { // No Content-Type for FormData
          'Authorization': `Bearer ${getToken()}`
        }
      });
      document.getElementById('cv-status').textContent = 'Oui';
      document.getElementById('cv-status').className = 'font-bold text-green-600';
    } catch {}
  };
  input.click();
}

// Modals
function showAuthModal(type) {
  document.getElementById('auth-modal').classList.remove('hidden');
  if (type === 'register') toggleAuthForm();
  document.getElementById('login-username')?.focus();
}

function closeAuthModal() {
  document.getElementById('auth-modal').classList.add('hidden');
}

function toggleAuthForm() {
  document.getElementById('login-form').classList.toggle('hidden');
  document.getElementById('register-form').classList.toggle('hidden');
  document.getElementById('modal-title').textContent = document.getElementById('login-form').classList.contains('hidden') ? 'Inscription' : 'Connexion';
  document.getElementById('switch-auth').textContent = document.getElementById('login-form').classList.contains('hidden') ? 'Déjà un compte ? Connexion' : 'Pas de compte ? Inscription';
}

function closeNewSessionModal() {
  document.getElementById('new-session-modal').classList.add('hidden');
}

// UI Helpers
function showSpinner() {
  document.getElementById('loading-spinner')?.classList.remove('hidden');
}

function hideSpinner() {
  document.getElementById('loading-spinner')?.classList.add('hidden');
}

function showMobileMenu() {
  document.getElementById('mobile-menu').classList.toggle('hidden');
  document.getElementById('mobile-menu-btn').querySelector('i').classList.toggle('fa-bars');
  document.getElementById('mobile-menu-btn').querySelector('i').classList.toggle('fa-times');
}

// Audio & WS (Interview page)
let mediaRecorder;
let audioChunks = [];
let recording = false;

async function toggleRecording() {
  const btn = document.getElementById('record-btn');
  
  if (!mediaRecorder) {
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      mediaRecorder = new MediaRecorder(stream);
      
      mediaRecorder.ondataavailable = (e) => audioChunks.push(e.data);
      mediaRecorder.onstop = sendAudioToWS;
    } catch (err) {
      alert('Micro requis');
      return;
    }
  }
  
  if (recording) {
    mediaRecorder.stop();
    recording = false;
    btn.innerHTML = '<i class="fas fa-microphone"></i>';
    document.getElementById('recording-indicator').classList.add('hidden');
  } else {
    audioChunks = [];
    mediaRecorder.start();
    recording = true;
    btn.innerHTML = '<i class="fas fa-stop"></i>';
    document.getElementById('recording-indicator').classList.remove('hidden');
    
    // 2min timeout
    setTimeout(() => {
      if (recording) toggleRecording();
    }, 120000);
  }
}

function sendAudioToWS() {
  if (audioChunks.length) {
    const audioBlob = new Blob(audioChunks, { type: 'audio/webm' });
    const reader = new FileReader();
    reader.onload = () => {
      if (wsConnection && wsConnection.readyState === WebSocket.OPEN) {
        wsConnection.send(JSON.stringify({
          type: 'audio_chunk',
          audio: reader.result.split(',')[1] // base64
        }));
      }
    };
    reader.readAsDataURL(audioBlob);
  }
}

function playResponse() {
  // Play last AI audio
}

document.addEventListener('DOMContentLoaded', checkAuthStatus);
document.getElementById('mobile-menu-btn')?.addEventListener('click', showMobileMenu);

