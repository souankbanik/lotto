/**
 * LottoGlobe App Engine
 * Core vanilla JavaScript functionality for LottoGlobe interactive dashboards.
 */

document.addEventListener('DOMContentLoaded', () => {
  console.log('LottoGlobe App Engine Initialized.');
  console.info('Developer Note: Ensure a square 32x32px or 64x64px PNG icon file named "favicon.png" is placed inside "assets/images/" to load browser tab favicons correctly.');
  
  // Dynamically update today's date in the main H1 heading
  const h1 = document.querySelector('h1');
  if (h1 && (h1.textContent.includes('Today') || h1.textContent.includes('Result'))) {
    const today = getISTTime();
    const dateStr = `${today.getDate()}-${today.getMonth() + 1}-${today.getFullYear()}`;
    h1.textContent = h1.textContent.replace(/\(\d{1,2}-\d{1,2}-\d{4}\)/, `(${dateStr})`).replace(/\d{1,2}-\d{1,2}-\d{4}/, dateStr);
  }
  
  // Highlight active navigation link based on current path
  const currentPath = window.location.pathname;
  const navLinks = document.querySelectorAll('.nav-link');
  
  navLinks.forEach(link => {
    // If the path contains the link href, mark it active
    const href = link.getAttribute('href');
    if (href && href !== '../' && currentPath.includes(href.replace('../', ''))) {
      link.classList.add('active');
    }
  });

  // Setup click interactivity for lottery balls
  setupBallInteractivity();



  // Load India tab listener if on the India subpage
  if (currentPath.includes('/in/') || currentPath.endsWith('in/index.html')) {
    setupIndiaTabs();
    setupSambadArchive();
    setupBlogPortal();
    setupDiscoverMoreDrawer();
  }

  // Setup yesterday toggle handler
  setupYesterdayToggle();

  // Setup live countdown timer handler
  setupCountdownTimer();
});

/**
 * Setup click interactivity for lottery balls to toggle active class
 * @param {HTMLElement|HTMLDocument} container The container to search within
 */
function setupBallInteractivity(container = document) {
  const balls = container.querySelectorAll('.lottery-ball');
  balls.forEach(ball => {
    if (!ball.dataset.listenerAttached) {
      ball.addEventListener('click', () => {
        ball.classList.toggle('active');
        console.log(`Ball ${ball.textContent.trim()} clicked.`);
      });
      ball.dataset.listenerAttached = 'true';
    }
  });
}



/**
 * Setup tab switching behaviour for the India lottery results page
 */
function setupIndiaTabs() {
  const tabButtons = document.querySelectorAll('.tab-btn');
  const drawPanels = document.querySelectorAll('.draw-panel');
  if (tabButtons.length === 0) return; // Exit early for direct columns layout

  tabButtons.forEach(btn => {
    btn.addEventListener('click', () => {
      const targetTab = btn.getAttribute('data-target');
      if (!targetTab) return;

      // Toggle active classes on buttons
      tabButtons.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');

      // Toggle active classes on draw panels
      drawPanels.forEach(panel => {
        if (panel.getAttribute('id') === targetTab) {
          panel.classList.add('active');
        } else {
          panel.classList.remove('active');
        }
      });

      console.log(`Switched to tab: ${targetTab}`);
    });
  });
}

/**
 * Setup simulated archive lookups for Sambad calendar
 */
function setupSambadArchive() {
  const archiveBtns = document.querySelectorAll('.archive-btn, .sambad-link');
  const archiveDisplay = document.getElementById('archive-log-display');

  archiveBtns.forEach(btn => {
    btn.addEventListener('click', (e) => {
      e.preventDefault();
      const date = btn.getAttribute('data-date');
      const time = btn.getAttribute('data-time');
      const game = btn.getAttribute('data-game');
      
      if (!date || !time) return;

      // Generate simulated drawing result logs for the past days
      const mockSeries = ['A', 'B', 'C', 'D', 'E', 'G', 'H', 'K', 'L', 'M'];
      const randomSeries = mockSeries[Math.floor(Math.random() * mockSeries.length)];
      const randomNum1st = Math.floor(10000 + Math.random() * 90000);
      const ticket1st = `${Math.floor(10 + Math.random() * 89)}${randomSeries} ${randomNum1st}`;
      
      const tickets2nd = Array.from({length: 5}, () => Math.floor(10000 + Math.random() * 90000)).join(', ');
      const tickets3rd = Array.from({length: 5}, () => Math.floor(1000 + Math.random() * 9000)).join(', ');

      if (archiveDisplay) {
        archiveDisplay.style.display = 'block';
        archiveDisplay.innerHTML = `
          <div class="card" style="border-top: 4px solid var(--color-accent); margin-top: var(--spacing-6); padding: var(--spacing-4);">
            <h4 style="margin-bottom: var(--spacing-2); color: var(--color-foreground);">${game} Result for ${date} (${time})</h4>
            <div style="font-family: var(--font-body); font-size: var(--text-sm); line-height: 1.8;">
              <p><strong>1st Prize (₹1 Crore):</strong> <span style="font-family: var(--font-numeric); color: #dc2626; font-weight: 700; font-size: 1.1rem; background-color: #fef2f2; padding: 2px 6px; border-radius: 4px; border: 1px dashed #fca5a5;">${ticket1st}</span></p>
              <p><strong>2nd Prize (₹9,000):</strong> <span style="font-family: var(--font-numeric);">${tickets2nd}</span></p>
              <p><strong>3rd Prize (₹500):</strong> <span style="font-family: var(--font-numeric);">${tickets3rd}</span></p>
            </div>
          </div>
        `;
        // Scroll to the display block
        archiveDisplay.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
      } else {
        alert(`Sambad Portal Log: \n${game} (${time}) on ${date}\n1st Prize: ${ticket1st}\n2nd: ${tickets2nd}`);
      }
    });
  });
}

/**
 * Setup smooth scrolling for the blog portal result anchors
 */
function setupBlogPortal() {
  const scrollButtons = document.querySelectorAll('.blog-btn-blue, .wp-block-button__link, .main-nav a[href^="#"], .blog-nav-link[href^="#"]');
  scrollButtons.forEach(btn => {
    btn.addEventListener('click', (e) => {
      const targetId = btn.getAttribute('href');
      if (targetId && targetId.startsWith('#')) {
        e.preventDefault();
        const targetEl = document.querySelector(targetId);
        if (targetEl) {
          targetEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      }
    });
  });
}

/**
 * Dynamically compute relative prefix to assets folder based on route depth
 */
function getAssetPrefix() {
  const path = window.location.pathname;
  const cleanPath = path.replace(/^\/|\/$/g, '');
  const segments = cleanPath.split('/');
  
  if (path.includes('/in/dear-lottery-result-') || segments.length >= 2) {
    return '../../';
  } else if (path.includes('/in') || segments.includes('in')) {
    return '../';
  } else {
    return '';
  }
}

/**
 * Setup yesterday link click handler to swap image views and titles dynamically
 */
function setupYesterdayToggle() {
  const yesterdayLinks = document.querySelectorAll('a[href*="yesterday"], .yesterday-link');
  yesterdayLinks.forEach(link => {
    link.addEventListener('click', (e) => {
      isYesterdayActive = true;
      
      const img1pm = document.getElementById('draw-1pm-img');
      const img6pm = document.getElementById('draw-6pm-img');
      const img8pm = document.getElementById('draw-8pm-img');
      
      // Hide all banners and placeholders, show images immediately
      const keys = ['1pm', '6pm', '8pm'];
      keys.forEach(key => {
        const banner = document.getElementById(`countdown-banner-${key}`);
        if (banner) banner.style.display = 'none';
        const placeholder = document.getElementById(`placeholder-${key}`);
        if (placeholder) placeholder.style.display = 'none';
        const img = document.getElementById(`draw-${key}-img`);
        if (img) img.style.display = 'block';
      });
      stopAllPolling();
      
      if (img1pm || img6pm || img8pm) {
        e.preventDefault();
        
        const prefix = getAssetPrefix();
        console.log(`Swapping drawing images inline to yesterday's archive. Prefix: ${prefix}`);
        
        if (img1pm) img1pm.src = `${prefix}assets/images/archive/result_1pm_yesterday.png`;
        if (img6pm) img6pm.src = `${prefix}assets/images/archive/result_6pm_yesterday.png`;
        if (img8pm) img8pm.src = `${prefix}assets/images/archive/result_8pm_yesterday.png`;
        
        // Update headers to yesterday dynamically
        const yesterday = new Date(new Date().getTime() - 24 * 60 * 60 * 1000);
        const yesterdayDateStr = `${yesterday.getDate()}-${yesterday.getMonth() + 1}-${yesterday.getFullYear()}`;
        
        const h1 = document.querySelector('h1');
        if (h1 && h1.textContent.includes('Today')) {
          h1.textContent = h1.textContent.replace('Today', 'Yesterday').replace(/\d{1,2}-\d{1,2}-\d{4}/, yesterdayDateStr);
        }
        const h2s = document.querySelectorAll('h2');
        h2s.forEach(h2 => {
          if (h2.textContent.includes('Today')) {
            h2.textContent = h2.textContent.replace('Today', 'Yesterday');
          }
        });
        
        // Mark link as active in menu
        document.querySelectorAll('.menu-item a').forEach(el => el.classList.remove('active'));
        link.classList.add('active');
      }
    });
  });
  
  // If we are already on the yesterday page, swap images immediately
  if (window.location.pathname.includes('dear-lottery-result-yesterday')) {
    isYesterdayActive = true;
    const prefix = getAssetPrefix();
    const img1pm = document.getElementById('draw-1pm-img');
    const img6pm = document.getElementById('draw-6pm-img');
    const img8pm = document.getElementById('draw-8pm-img');
    if (img1pm) img1pm.src = `${prefix}assets/images/archive/result_1pm_yesterday.png`;
    if (img6pm) img6pm.src = `${prefix}assets/images/archive/result_6pm_yesterday.png`;
    if (img8pm) img8pm.src = `${prefix}assets/images/archive/result_8pm_yesterday.png`;
  }
}

// Global variables to keep track of initial headers for polling
const initialImgHeaders = {
  '1pm': null,
  '6pm': null,
  '8pm': null
};
const pollIntervalIds = {
  '1pm': null,
  '6pm': null,
  '8pm': null
};

// State of drawing uploads today (scraped and updated)
const drawUploadStatus = {
  '1pm': false,
  '6pm': false,
  '8pm': false
};

let isYesterdayActive = false;

/**
 * Setup live countdown timer for closest upcoming Indian lottery draw
 */
function setupCountdownTimer() {
  if (window.location.pathname.includes('yesterday')) {
    isYesterdayActive = true;
    return; // Do not run on yesterday pages
  }

  const keys = ['1pm', '6pm', '8pm'];
  const banners = {};
  const images = {};
  const prefix = getAssetPrefix();
  
  const imgUrls = {
    '1pm': `${prefix}assets/images/dear_result_1pm.png`,
    '6pm': `${prefix}assets/images/dear_result_6pm.png`,
    '8pm': `${prefix}assets/images/dear_result_8pm.png`
  };

  keys.forEach(key => {
    images[key] = document.getElementById(`draw-${key}-img`);
    let banner = document.getElementById(`countdown-banner-${key}`);
    
    // Inject banner if missing and image exists
    if (!banner && images[key]) {
      banner = document.createElement('div');
      banner.id = `countdown-banner-${key}`;
      banner.className = 'countdown-banner';
      banner.style.display = 'none';
      
      const label = document.createElement('div');
      label.className = 'countdown-label';
      label.textContent = 'NEXT LIVE DRAW IN:';
      banner.appendChild(label);
      
      const timer = document.createElement('div');
      timer.className = 'countdown-timer';
      timer.textContent = '00h : 00m : 00s';
      banner.appendChild(timer);
      
      const badge = document.createElement('div');
      badge.className = 'countdown-live-badge';
      badge.style.display = 'none';
      badge.innerHTML = '<span class="pulsing-dot"></span> DRAW LIVE: Fetching Latest Official Sheet...';
      banner.appendChild(badge);
      
      const img = images[key];
      const insertTarget = img.closest('figure') || img;
      insertTarget.parentNode.insertBefore(banner, insertTarget);
    }
    banners[key] = banner;

    // Inject placeholder if missing and image exists
    let placeholder = document.getElementById(`placeholder-${key}`);
    if (!placeholder && images[key]) {
      placeholder = document.createElement('div');
      placeholder.id = `placeholder-${key}`;
      placeholder.className = 'chart-placeholder';
      placeholder.style.display = 'none';
      
      const spinner = document.createElement('div');
      spinner.className = 'chart-spinner';
      placeholder.appendChild(spinner);
      
      const textDiv = document.createElement('div');
      textDiv.className = 'placeholder-text';
      if (key === '6pm') {
        textDiv.textContent = 'Official Chart Uploading in progress...';
      } else {
        textDiv.innerHTML = `Draw starts in <span id="countdown-text-${key}">--:--</span>`;
      }
      placeholder.appendChild(textDiv);
      
      const img = images[key];
      img.parentNode.insertBefore(placeholder, img);
    }
  });

  if (!banners['1pm'] && !banners['6pm'] && !banners['8pm']) return;

  function updateTimer() {
    if (isYesterdayActive) {
      // Hide all banners and placeholders, show images
      Object.keys(banners).forEach(key => {
        if (banners[key]) banners[key].style.display = 'none';
        const placeholder = document.getElementById(`placeholder-${key}`);
        if (placeholder) placeholder.style.display = 'none';
        const img = document.getElementById(`draw-${key}-img`);
        if (img) img.style.display = 'block';
      });
      stopAllPolling();
      return;
    }

    const details = getNextDrawDetails();
    const activeKey = details.drawKey;
    
    // Update active banner and hide others
    Object.keys(banners).forEach(key => {
      const banner = banners[key];
      if (!banner) return;
      if (key === activeKey) {
        banner.style.display = 'flex';
      } else {
        banner.style.display = 'none';
      }
    });

    const activeBanner = banners[activeKey];
    if (!activeBanner) return;

    const timerEl = activeBanner.querySelector('.countdown-timer');
    const badgeEl = activeBanner.querySelector('.countdown-live-badge');
    const labelEl = activeBanner.querySelector('.countdown-label');

    const totalSeconds = Math.floor(details.timeDifferenceMs / 1000);

    if (totalSeconds <= 0) {
      // Countdown hit 00:00:00!
      if (timerEl) timerEl.style.display = 'none';
      if (labelEl) labelEl.style.display = 'none';
      if (badgeEl) badgeEl.style.display = 'flex';
    } else {
      // Countdown running
      if (timerEl) {
        timerEl.style.display = 'block';
        const h = Math.floor(totalSeconds / 3600);
        const m = Math.floor((totalSeconds % 3600) / 60);
        const s = totalSeconds % 60;
        timerEl.textContent = `${String(h).padStart(2, '0')}h : ${String(m).padStart(2, '0')}m : ${String(s).padStart(2, '0')}s`;
      }
      if (labelEl) {
        labelEl.style.display = 'block';
        labelEl.textContent = `NEXT LIVE DRAW IN (${details.label}):`;
      }
      if (badgeEl) badgeEl.style.display = 'none';
    }

    // Trigger polling for any draw that is not updated today and has passed its draw time
    const istTime = getISTTime();
    const drawHours = { '1pm': 13, '6pm': 18, '8pm': 20 };
    Object.keys(drawUploadStatus).forEach(key => {
      if (!drawUploadStatus[key]) {
        const drawTime = new Date(istTime);
        drawTime.setHours(drawHours[key], 0, 0, 0);
        if (istTime >= drawTime) {
          const targetImg = images[key];
          const imgUrl = imgUrls[key];
          if (targetImg && imgUrl && !pollIntervalIds[key]) {
            startPollingForImageUpdate(targetImg, imgUrl, key);
          }
        }
      }
    });

    // Always update visual placeholders based on statuses
    updatePlaceholders();
  }

  // Determine drawing status today on load, then start timer loop
  initDrawStatuses(() => {
    keys.forEach(key => {
      if (drawUploadStatus[key] && images[key]) {
        const prefix = getAssetPrefix();
        images[key].src = `${prefix}assets/images/dear_result_${key}.png?v=${key}`;
      }
    });
    updateTimer();
    const timerIntervalId = setInterval(updateTimer, 1000);
    
    window.addEventListener('unload', () => {
      clearInterval(timerIntervalId);
      stopAllPolling();
    });
  });
}

/**
 * Check ETag/Last-Modified of drawings on page load to see if they've been updated today
 */
function initDrawStatuses(callback) {
  const keys = ['1pm', '6pm', '8pm'];
  const drawHours = { '1pm': 13, '6pm': 18, '8pm': 20 };
  const prefix = getAssetPrefix();
  
  const imgUrls = {
    '1pm': `${prefix}assets/images/dear_result_1pm.png`,
    '6pm': `${prefix}assets/images/dear_result_6pm.png`,
    '8pm': `${prefix}assets/images/dear_result_8pm.png`
  };

  let completed = 0;
  keys.forEach(key => {
    fetch(imgUrls[key] + '?t=' + Date.now(), { method: 'HEAD' })
      .then(res => {
        const lastModified = res.headers.get('Last-Modified');
        drawUploadStatus[key] = isUpdatedToday(lastModified, drawHours[key]);
        console.log(`Initial status for ${key}: updatedToday=${drawUploadStatus[key]}`);
      })
      .catch(err => {
        console.error(`Error checking initial status for ${key}:`, err);
        drawUploadStatus[key] = false;
      })
      .finally(() => {
        completed++;
        if (completed === keys.length) {
          callback();
        }
      });
  });
}

/**
 * Checks if the Last-Modified timestamp belongs to today's date in IST and is after the draw hour
 */
function isUpdatedToday(lastModifiedStr, drawHour) {
  if (!lastModifiedStr) return false;
  const lastModified = new Date(lastModifiedStr);
  
  const istTime = getISTTime();
  
  // Convert lastModified to IST
  const lmUtc = lastModified.getTime() + lastModified.getTimezoneOffset() * 60000;
  const lmIst = new Date(lmUtc + 5.5 * 3600000); // UTC+5:30
  
  const sameDay = lmIst.getFullYear() === istTime.getFullYear() &&
                  lmIst.getMonth() === istTime.getMonth() &&
                  lmIst.getDate() === istTime.getDate();
                  
  if (!sameDay) return false;
  
  // Return true only if it was modified at or after the draw hour
  return lmIst.getHours() >= drawHour;
}

/**
 * Returns current Date adjusted to IST timezone (UTC+5:30)
 */
function getISTTime() {
  const now = new Date();
  const utc = now.getTime() + now.getTimezoneOffset() * 60000;
  const istOffset = 5.5 * 3600000;
  return new Date(utc + istOffset);
}

/**
 * Calculates time remaining to the next un-uploaded draw slot based on IST time clock
 */
function getNextDrawDetails() {
  const istTime = getISTTime();
  const currentHours = istTime.getHours();
  const currentMinutes = istTime.getMinutes();
  const currentSeconds = istTime.getSeconds();
  const totalSecondsToday = currentHours * 3600 + currentMinutes * 60 + currentSeconds;
  
  let drawKey = '1pm';
  let label = '1:00 PM';
  let targetHours = 13;
  let targetMinutes = 0;
  let targetDate = new Date(istTime);

  // Switch slots based on clock time:
  // 1:00 PM = 13:00 = 46800 seconds
  // 6:00 PM = 18:00 = 64800 seconds
  // 8:00 PM = 20:00 = 72000 seconds
  if (totalSecondsToday < 13 * 3600) {
    drawKey = '1pm';
    label = '1:00 PM';
    targetHours = 13;
    targetMinutes = 0;
  } else if (totalSecondsToday < 18 * 3600) {
    drawKey = '6pm';
    label = '6:00 PM';
    targetHours = 18;
    targetMinutes = 0;
  } else if (totalSecondsToday < 20 * 3600) {
    drawKey = '8pm';
    label = '8:00 PM';
    targetHours = 20;
    targetMinutes = 0;
  } else {
    // All draws for today have started or passed, target tomorrow 1:00 PM
    drawKey = '1pm';
    label = '1:00 PM';
    targetHours = 13;
    targetMinutes = 0;
    targetDate.setDate(targetDate.getDate() + 1);
  }
  
  targetDate.setHours(targetHours, targetMinutes, 0, 0);
  const timeDifferenceMs = targetDate.getTime() - istTime.getTime();
  
  return {
    drawKey,
    label,
    timeDifferenceMs,
    targetDateIST: targetDate
  };
}

/**
 * Update mock images placeholders visibility and countdown indicators
 */
function updatePlaceholders() {
  if (isYesterdayActive) return;

  const istTime = getISTTime();
  const keys = ['1pm', '6pm', '8pm'];
  const drawHours = { '1pm': 13, '6pm': 18, '8pm': 20 };
  
  keys.forEach(key => {
    const isUpdated = drawUploadStatus[key];
    const placeholder = document.getElementById(`placeholder-${key}`);
    const img = document.getElementById(`draw-${key}-img`);
    
    if (!placeholder || !img) return;
    
    if (isUpdated) {
      placeholder.style.display = 'none';
      img.style.display = 'block';
    } else {
      placeholder.style.display = 'flex';
      img.style.display = 'none';
      
      const textSpan = document.getElementById(`countdown-text-${key}`);
      if (textSpan) {
        const target = new Date(istTime);
        target.setHours(drawHours[key], 0, 0, 0);
        let diffMs = target.getTime() - istTime.getTime();
        
        if (diffMs < 0) {
          // It's past the draw time, but still not uploaded
          const parentText = textSpan.parentElement;
          if (parentText) {
            parentText.textContent = "Official Chart Uploading in progress...";
          }
        } else {
          const mins = Math.ceil(diffMs / 60000);
          if (mins >= 60) {
            const h = Math.floor(mins / 60);
            const m = mins % 60;
            textSpan.textContent = `${h}h ${m} mins`;
          } else {
            textSpan.textContent = `${mins} mins`;
          }
        }
      }
    }
  });
}

/**
 * Polls the image headers (Last-Modified / ETag) using cache-busting to detect updates on backend
 */
function startPollingForImageUpdate(imgElement, imgUrl, drawKey) {
  if (pollIntervalIds[drawKey]) return; // Already polling
  
  console.log(`Starting image updates check on: ${imgUrl} for ${drawKey}`);
  
  fetch(imgUrl, { method: 'HEAD' })
    .then(res => {
      initialImgHeaders[drawKey] = res.headers.get('Last-Modified') || res.headers.get('ETag');
      console.log(`Initial header value for ${drawKey}: ${initialImgHeaders[drawKey]}`);
      
      pollIntervalIds[drawKey] = setInterval(() => {
        const cacheBusterUrl = `${imgUrl}?t=${Date.now()}`;
        fetch(cacheBusterUrl, { method: 'HEAD' })
          .then(resPoll => {
            const currentHeader = resPoll.headers.get('Last-Modified') || resPoll.headers.get('ETag');
            console.log(`Polling check for ${drawKey}: current=${currentHeader}, initial=${initialImgHeaders[drawKey]}`);
            
            const drawHours = { '1pm': 13, '6pm': 18, '8pm': 20 };
            if (currentHeader && currentHeader !== initialImgHeaders[drawKey] && isUpdatedToday(currentHeader, drawHours[drawKey])) {
              console.log(`${drawKey} image has been updated on the server today!`);
              
              drawUploadStatus[drawKey] = true;
              imgElement.src = `${imgUrl}?v=${drawKey}`;
              
              updatePlaceholders();
              stopPolling(drawKey);
            }
          })
          .catch(err => console.error(`Error polling image header for ${drawKey}:`, err));
      }, 10000);
    })
    .catch(err => console.error(`Error fetching initial image header for ${drawKey}:`, err));
}

/**
 * Stop active image polling loop for a specific draw
 */
function stopPolling(drawKey) {
  if (pollIntervalIds[drawKey]) {
    clearInterval(pollIntervalIds[drawKey]);
    pollIntervalIds[drawKey] = null;
    initialImgHeaders[drawKey] = null;
    console.log(`Stopped image polling for ${drawKey}.`);
  }
}

/**
 * Stop all active polling loops
 */
function stopAllPolling() {
  const keys = ['1pm', '6pm', '8pm'];
  keys.forEach(key => stopPolling(key));
}

/**
 * Setup Discover More Contextual Drawer/Accordion component
 */
function setupDiscoverMoreDrawer() {
  const menuItems = document.querySelectorAll('.menu-list-item');
  if (menuItems.length === 0) return;

  menuItems.forEach(item => {
    const header = item.querySelector('.menu-list-header');

    if (header) {
      header.addEventListener('click', (e) => {
        const isActive = item.classList.contains('active');
        
        // Remove active class from all other items first
        menuItems.forEach(el => {
          if (el !== item) el.classList.remove('active');
        });
        
        const isMobile = window.innerWidth <= 768;
        if (isMobile) {
          // Toggle on mobile (accordion mode)
          item.classList.toggle('active');
        } else {
          // Always active on click/hover for desktop
          item.classList.add('active');
        }
      });
    }

    // Hover handler for desktop
    item.addEventListener('mouseenter', () => {
      if (window.innerWidth > 768) {
        menuItems.forEach(el => el.classList.remove('active'));
        item.classList.add('active');
      }
    });
  });
}

