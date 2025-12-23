/**
 * MarkasCoin - Main JavaScript
 * Developer: MarkasCoin Team
 */

document.addEventListener('DOMContentLoaded', function() {
    initDarkMode();
    initMobileMenu();
    initSidebarCrypto();
    initLazyLoading();
    initSmoothScroll();
});

// =============================================
// DARK MODE
// =============================================
function initDarkMode() {
    const darkModeToggle = document.getElementById('darkModeToggle');
    const html = document.documentElement;
    
    // Check saved preference or system preference
    const savedTheme = localStorage.getItem('theme');
    const systemDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
    
    if (savedTheme === 'dark' || (!savedTheme && systemDark)) {
        html.classList.add('dark');
    }
    
    if (darkModeToggle) {
        darkModeToggle.addEventListener('click', () => {
            html.classList.toggle('dark');
            localStorage.setItem('theme', html.classList.contains('dark') ? 'dark' : 'light');
        });
    }
}

// =============================================
// MOBILE MENU
// =============================================
function initMobileMenu() {
    const mobileMenuBtn = document.getElementById('mobileMenuBtn');
    const mobileMenu = document.getElementById('mobileMenu');
    
    if (mobileMenuBtn && mobileMenu) {
        mobileMenuBtn.addEventListener('click', () => {
            mobileMenu.classList.toggle('hidden');
            const icon = mobileMenuBtn.querySelector('i');
            icon.classList.toggle('fa-bars');
            icon.classList.toggle('fa-times');
        });
    }
}

// =============================================
// SIDEBAR CRYPTO PRICES
// =============================================
function initSidebarCrypto() {
    const container = document.getElementById('sidebarCryptoPrices');
    if (!container) return;
    
    loadSidebarPrices();
    setInterval(loadSidebarPrices, 60000); // Update every minute
}

function loadSidebarPrices() {
    const container = document.getElementById('sidebarCryptoPrices');
    if (!container) return;
    
    fetch('/api/crypto/prices?limit=5')
        .then(res => res.json())
        .then(data => {
            if (data.success && data.data) {
                container.innerHTML = data.data.map(coin => `
                    <a href="/coin/${coin.id}" class="flex items-center justify-between p-2 rounded-lg hover:bg-gray-50 dark:hover:bg-gray-700/50 transition-colors">
                        <div class="flex items-center gap-3">
                            <img src="${coin.image}" alt="${coin.name}" class="w-8 h-8">
                            <div>
                                <span class="font-medium text-gray-900 dark:text-white">${coin.symbol.toUpperCase()}</span>
                                <p class="text-xs text-gray-500">${coin.name}</p>
                            </div>
                        </div>
                        <div class="text-right">
                            <p class="font-medium text-gray-900 dark:text-white text-sm">
                                ${formatCurrency(coin.current_price)}
                            </p>
                            <span class="text-xs ${coin.price_change_percentage_24h >= 0 ? 'text-green-500' : 'text-red-500'}">
                                ${coin.price_change_percentage_24h >= 0 ? '+' : ''}${coin.price_change_percentage_24h?.toFixed(2) || 0}%
                            </span>
                        </div>
                    </a>
                `).join('');
            }
        })
        .catch(err => {
            console.log('Sidebar crypto error:', err);
            container.innerHTML = '<p class="text-sm text-gray-500 text-center">Gagal memuat data</p>';
        });
}

// =============================================
// LAZY LOADING
// =============================================
function initLazyLoading() {
    const images = document.querySelectorAll('img[data-src]');
    
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.removeAttribute('data-src');
                observer.unobserve(img);
            }
        });
    });
    
    images.forEach(img => imageObserver.observe(img));
}

// =============================================
// SMOOTH SCROLL
// =============================================
function initSmoothScroll() {
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
}

// =============================================
// HELPER FUNCTIONS
// =============================================
function formatCurrency(amount, currency = 'IDR') {
    if (amount === null || amount === undefined) return 'Rp 0';
    
    if (currency === 'IDR') {
        if (amount >= 1000000000) {
            return 'Rp ' + (amount / 1000000000).toFixed(2) + ' M';
        } else if (amount >= 1000000) {
            return 'Rp ' + (amount / 1000000).toFixed(2) + ' Jt';
        } else if (amount >= 1000) {
            return 'Rp ' + amount.toLocaleString('id-ID');
        } else {
            return 'Rp ' + amount.toFixed(4);
        }
    }
    
    return '$' + amount.toLocaleString('en-US', { minimumFractionDigits: 2 });
}

function formatNumber(num) {
    if (num >= 1000000000) return (num / 1000000000).toFixed(1) + 'M';
    if (num >= 1000000) return (num / 1000000).toFixed(1) + 'Jt';
    if (num >= 1000) return (num / 1000).toFixed(1) + 'Rb';
    return num.toString();
}

function timeAgo(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const seconds = Math.floor((now - date) / 1000);
    
    if (seconds < 60) return 'Baru saja';
    if (seconds < 3600) return Math.floor(seconds / 60) + ' menit yang lalu';
    if (seconds < 86400) return Math.floor(seconds / 3600) + ' jam yang lalu';
    if (seconds < 604800) return Math.floor(seconds / 86400) + ' hari yang lalu';
    if (seconds < 2592000) return Math.floor(seconds / 604800) + ' minggu yang lalu';
    
    return date.toLocaleDateString('id-ID', { day: 'numeric', month: 'short', year: 'numeric' });
}

// =============================================
// SHARE FUNCTIONS
// =============================================
function shareToFacebook(url, title) {
    window.open(
        `https://www.facebook.com/sharer/sharer.php?u=${encodeURIComponent(url)}`,
        'facebook-share',
        'width=580,height=296'
    );
}

function shareToTwitter(url, title) {
    window.open(
        `https://twitter.com/intent/tweet?text=${encodeURIComponent(title)}&url=${encodeURIComponent(url)}`,
        'twitter-share',
        'width=550,height=235'
    );
}

function shareToWhatsapp(url, title) {
    window.open(
        `https://wa.me/?text=${encodeURIComponent(title + ' ' + url)}`,
        'whatsapp-share'
    );
}

function shareToTelegram(url, title) {
    window.open(
        `https://t.me/share/url?url=${encodeURIComponent(url)}&text=${encodeURIComponent(title)}`,
        'telegram-share'
    );
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        alert('Link berhasil disalin!');
    });
}

// =============================================
// NOTIFICATION
// =============================================
function showNotification(message, type = 'info') {
    const colors = {
        success: 'bg-green-500',
        error: 'bg-red-500',
        warning: 'bg-yellow-500',
        info: 'bg-blue-500'
    };
    
    const notification = document.createElement('div');
    notification.className = `fixed top-20 right-4 px-6 py-4 rounded-xl shadow-lg text-white ${colors[type]} z-50 animate-slide-down`;
    notification.innerHTML = `
        <div class="flex items-center gap-3">
            <span>${message}</span>
            <button onclick="this.parentElement.parentElement.remove()" class="hover:opacity-75">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.style.opacity = '0';
        setTimeout(() => notification.remove(), 300);
    }, 5000);
}

// =============================================
// DEBOUNCE
// =============================================
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

// =============================================
// INFINITE SCROLL
// =============================================
function initInfiniteScroll(containerSelector, loadMoreCallback) {
    const container = document.querySelector(containerSelector);
    if (!container) return;
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                loadMoreCallback();
            }
        });
    }, { rootMargin: '100px' });
    
    const sentinel = document.createElement('div');
    sentinel.id = 'scroll-sentinel';
    container.appendChild(sentinel);
    observer.observe(sentinel);
}
