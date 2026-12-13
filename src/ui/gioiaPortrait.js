/**
 * GIOIA-B03-fedele-curiosa — Reusable interactive portrait controller
 * Preserves the exact pose tracking, damping, natural blinking, and click-smile physics
 * while exposing hooks for choreography, programmatic gaze, and clean teardown.
 */

function damp(current, target, speed, deltaTime) {
  const next = current + (target - current) * (1 - Math.exp(-speed * deltaTime));
  return Math.abs(target - next) < 0.0005 ? target : next;
}

function pointerVector(x, y, centerX, centerY, reach) {
  const dx = x - centerX;
  const dy = y - centerY;
  const angle = Math.atan2(dy, dx);
  const magnitude = Math.min(Math.hypot(dx, dy), reach);
  return { x: Math.cos(angle) * magnitude, y: Math.sin(angle) * magnitude };
}

class PoseSelector {
  constructor(poses, neutral, config) {
    this.poses = poses.filter((pose) => pose.direction);
    this.neutral = neutral;
    this.config = config;
    this.current = neutral;
    this.changedAt = -Infinity;
  }

  reset() {
    this.current = this.neutral;
    this.changedAt = -Infinity;
  }

  select(x, y, now) {
    const distance = Math.hypot(x, y);
    const direction = Math.atan2(y, x);
    const isNeutral = this.current === this.neutral;
    const deadZone = isNeutral ? this.config.deadZone : this.config.exitZone;
    let next = this.neutral;

    if (distance >= deadZone) {
      let bestScore = this.config.directionThreshold;
      for (const pose of this.poses) {
        const angle = Math.atan2(pose.direction[1], pose.direction[0]);
        const score = Math.cos(direction - angle) * pose.directionConfidence;
        const preference = pose.id === this.current ? this.config.hysteresis : 0;
        if (score + preference > bestScore) {
          bestScore = score + preference;
          next = pose.id;
        }
      }
    }

    if (next !== this.current && now - this.changedAt >= this.config.poseHoldMs) {
      this.current = next;
      this.changedAt = now;
    }
    return this.current;
  }
}

class BlinkController {
  constructor(frames, config) {
    this.frames = frames;
    this.config = config;
    this.reset();
  }

  reset() {
    this.pose = null;
    this.nextAt = Infinity;
    this.double = false;
  }

  interval() {
    const { minIntervalMs, maxIntervalMs } = this.config;
    return minIntervalMs + Math.random() * (maxIntervalMs - minIntervalMs);
  }

  sample(pose, now) {
    const eyes = this.frames[pose];
    if (!eyes) {
      this.reset();
      return pose;
    }

    if (this.pose !== pose) {
      this.pose = pose;
      this.nextAt = now + this.interval();
      this.double = false;
    }

    const { closeMs, closedMs, reopenMs, doubleChance, doubleDelayMs } = this.config;
    const elapsed = now - this.nextAt;
    if (elapsed < 0) return pose;
    if (elapsed < closeMs) return eyes.half ?? pose;
    if (elapsed < closeMs + closedMs) return eyes.closed;
    if (elapsed < closeMs + closedMs + reopenMs) return eyes.half ?? pose;

    if (!this.double && Math.random() < doubleChance) {
      this.double = true;
      this.nextAt = now + doubleDelayMs;
    } else {
      this.double = false;
      this.nextAt = now + this.interval();
    }
    return pose;
  }
}

let cachedPosesPromise = null;

function loadPoses(url) {
  if (!cachedPosesPromise) {
    cachedPosesPromise = fetch(url).then((r) => {
      if (!r.ok) throw new Error(`Failed to load poses from ${url}`);
      return r.json();
    });
  }
  return cachedPosesPromise;
}

export function mountGioiaPortrait(avatarEl, options = {}) {
  const {
    posesUrl = '/intro/gioia-poses.json',
    trackElement = window,
    clickElement = avatarEl,
    onPoseChange = null,
    onSmile = null,
    onReady = null,
    idlePose = 'smile',
  } = options;

  let canvas = avatarEl.querySelector('canvas');
  if (!canvas) {
    canvas = document.createElement('canvas');
    avatarEl.appendChild(canvas);
  }
  const context = canvas.getContext('2d');
  const preference = window.matchMedia('(prefers-reduced-motion: reduce)');

  const tracking = {
    deadZone: 66,
    exitZone: 48,
    directionThreshold: 0.74,
    hysteresis: 0.12,
    poseHoldMs: 155,
  };
  const blinkConfig = {
    minIntervalMs: 2700,
    maxIntervalMs: 4600,
    closeMs: 32,
    closedMs: 86,
    reopenMs: 40,
    doubleChance: 0.08,
    doubleDelayMs: 150,
  };
  const directions = { left: [-1, 0], right: [1, 0], up: [0, -1] };

  const frames = new Map();
  const pointer = { x: 0, y: 0, active: false };
  const motion = { x: 0, y: 0 };
  let overrideTarget = null;
  let selector = null;
  let blink = null;
  let layout = null;
  let smileUntil = 0;
  let smileCount = 0;
  let lastFrameTime = 0;
  let animationFrame = 0;
  let blinkWake = 0;
  let paused = false;
  let destroyed = false;
  let lastReportedPose = null;
  let ready = false;

  function requestDraw() {
    if (destroyed || paused || !ready) return;
    clearTimeout(blinkWake);
    if (!animationFrame && !document.hidden) {
      animationFrame = requestAnimationFrame(render);
    }
  }

  function release() {
    pointer.x = 0;
    pointer.y = 0;
    pointer.active = false;
    requestDraw();
  }

  function resize() {
    if (destroyed) return;
    const canvasBounds = canvas.getBoundingClientRect();
    const rect = avatarEl.getBoundingClientRect();
    if (!canvasBounds.width || !canvasBounds.height) return;
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(canvasBounds.width * dpr);
    canvas.height = Math.round(canvasBounds.height * dpr);
    context.setTransform(dpr, 0, 0, dpr, 0, 0);
    layout = {
      width: canvasBounds.width,
      height: canvasBounds.height,
      size: rect.width,
      faceX: rect.x + rect.width * 0.51,
      faceY: rect.y + rect.height * 0.4,
    };
    requestDraw();
  }

  function track(event) {
    if (destroyed || paused || preference.matches || !event.isPrimary || !layout) return;
    const rect = avatarEl.getBoundingClientRect();
    layout.faceX = rect.x + rect.width * 0.51;
    layout.faceY = rect.y + rect.height * 0.4;
    const reach = Math.min(layout.size * 0.62, 380);
    const point = pointerVector(event.clientX, event.clientY, layout.faceX, layout.faceY, reach);
    pointer.x = point.x / reach;
    pointer.y = point.y / reach;
    pointer.active = true;
    requestDraw();
  }

  function handleClick() {
    if (destroyed || paused || preference.matches) return;
    smileCount += 1;
    smileUntil = performance.now() + 950;
    if (onSmile) onSmile(smileCount);
    requestDraw();
  }

  function selectPose(now) {
    const targetActive = overrideTarget !== null || pointer.active;
    const trackingPose = selector.select(motion.x * 380, motion.y * 380, now);
    if (preference.matches || now < smileUntil || (!targetActive && trackingPose === 'front')) {
      return now < smileUntil ? 'smile' : idlePose;
    }
    return trackingPose;
  }

  function render(now) {
    animationFrame = 0;
    if (destroyed || paused || !layout) return;
    const dt = lastFrameTime ? Math.min((now - lastFrameTime) / 1000, 0.05) : 1 / 60;
    lastFrameTime = now;

    const tx = overrideTarget ? overrideTarget.x : pointer.x;
    const ty = overrideTarget ? overrideTarget.y : pointer.y;

    motion.x = preference.matches ? 0 : damp(motion.x, tx, 9, dt);
    motion.y = preference.matches ? 0 : damp(motion.y, ty, 9, dt);

    const pose = selectPose(now);
    const frameName = preference.matches ? pose : blink.sample(pose, now);
    const frame = frames.get(frameName) || frames.get('smile');
    const { width, height, size } = layout;
    const shift = Math.min(20, size * 0.035);

    context.clearRect(0, 0, width, height);
    context.save();
    context.translate(width / 2 + motion.x * shift, height / 2 + motion.y * shift * 0.72);
    context.rotate(motion.x * 0.039);
    context.drawImage(frame.image, -size / 2 + (frame.offset * size) / 512, -size / 2, size, size);
    context.restore();

    avatarEl.dataset.ready = 'true';
    avatarEl.dataset.pose = pose;
    avatarEl.dataset.frame = frameName;

    if (pose !== lastReportedPose) {
      lastReportedPose = pose;
      if (onPoseChange) onPoseChange(pose);
    }

    const pending =
      motion.x !== tx ||
      motion.y !== ty ||
      now < selector.changedAt + tracking.poseHoldMs ||
      blink.nextAt <= now;

    if (pending && !preference.matches) {
      requestDraw();
      return;
    }

    lastFrameTime = 0;
    const next = Math.min(blink.nextAt, now < smileUntil ? smileUntil : Infinity);
    if (Number.isFinite(next)) {
      blinkWake = setTimeout(requestDraw, Math.max(0, next - now));
    }
  }

  function onVisibility() {
    if (document.hidden) {
      cancelAnimationFrame(animationFrame);
      animationFrame = 0;
      clearTimeout(blinkWake);
      if (blink) blink.reset();
      release();
    } else {
      requestDraw();
    }
  }

  let resizeObserver = null;

  (async function init() {
    try {
      const sources = await loadPoses(posesUrl);
      if (destroyed) return;
      await Promise.allSettled(
        Object.entries(sources).map(async ([pose, data]) => {
          const image = new Image();
          image.src = data.url;
          await image.decode();
          frames.set(pose, { image, offset: data.offset || 0 });
        })
      );
      if (destroyed || !frames.has('smile')) return;
      if (!frames.has('front')) frames.set('front', frames.get('smile'));

      selector = new PoseSelector(
        Object.entries(directions)
          .filter(([id]) => frames.has(id))
          .map(([id, direction]) => ({ id, direction, directionConfidence: 1 })),
        'front',
        tracking
      );
      blink = new BlinkController(
        frames.has('blink') ? { front: { closed: 'blink' }, smile: { closed: 'blink' } } : {},
        blinkConfig
      );

      ready = true;
      trackElement.addEventListener('pointermove', track);
      if (trackElement !== window) {
        trackElement.addEventListener('pointerleave', release);
      }
      if (clickElement) {
        clickElement.addEventListener('click', handleClick);
      }
      window.addEventListener('blur', release);
      window.addEventListener('resize', resize);
      document.addEventListener('visibilitychange', onVisibility);

      resizeObserver = new ResizeObserver(resize);
      resizeObserver.observe(avatarEl);
      resize();
      if (onReady) onReady();
    } catch (err) {
      console.error('Gioia portrait init failed:', err);
    }
  })();

  return {
    setOverrideTarget(nx, ny) {
      overrideTarget = { x: nx, y: ny };
      requestDraw();
    },
    clearOverrideTarget() {
      overrideTarget = null;
      requestDraw();
    },
    triggerSmile(durationMs = 950) {
      smileUntil = performance.now() + durationMs;
      requestDraw();
    },
    pause() {
      paused = true;
      cancelAnimationFrame(animationFrame);
      animationFrame = 0;
      clearTimeout(blinkWake);
    },
    resume() {
      paused = false;
      resize();
      requestDraw();
    },
    resize,
    destroy() {
      destroyed = true;
      cancelAnimationFrame(animationFrame);
      clearTimeout(blinkWake);
      trackElement.removeEventListener('pointermove', track);
      if (trackElement !== window) trackElement.removeEventListener('pointerleave', release);
      if (clickElement) clickElement.removeEventListener('click', handleClick);
      window.removeEventListener('blur', release);
      window.removeEventListener('resize', resize);
      document.removeEventListener('visibilitychange', onVisibility);
      if (resizeObserver) resizeObserver.disconnect();
    },
  };
}
