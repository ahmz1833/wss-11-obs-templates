(() => {
  /*
   * One window per person and per kind (camera / screen share), for Google
   * Meet and Skyroom.
   *
   * - Windows never close on their own; only you close them.
   * - While a person's camera or screen share is off, their window shows the
   *   white WSS-11 mark on black.
   * - When that same person turns it back on, the video returns to the same
   *   window. Google Meet reuses MediaStreamTracks between participants, so
   *   windows are keyed by the participant tile, not by track id.
   * - Skyroom: one window per webcam (keyed by the name on the tile), one
   *   "Screen share" window (Skyroom shows one share at a time, so the OBS
   *   source stays put when the presenter changes) and one "Shared media"
   *   window for a played video file. The raw streams are shown: no Skyroom
   *   controls, titles or mirroring.
   *
   * Clicking the extension icon again opens windows for anyone new and leaves
   * existing windows as they are.
   */
  const PLATFORM = detectPlatform();
  const STATE_KEY = "__meetObsVideoState";
  const state = (window[STATE_KEY] ||= { windows: new Map(), loop: null });
  const windows = state.windows; // key -> { win, label, video, trackId }

  function detectPlatform() {
    if (location.hostname === "meet.google.com") return { id: "meet", title: "Meet" };
    // Skyroom also runs on customers' own domains: recognise its player markup too.
    if (
      /(^|\.)skyroom\.online$/i.test(location.hostname) ||
      document.querySelector(".video-grid .media-player, .media-block .media-player")
    ) {
      return { id: "skyroom", title: "Skyroom" };
    }
    return { id: "meet", title: "Meet" }; // generic: Meet's scan falls back to plain <video>s
  }

  // ---------------------------------------------------------------- identify

  function tileOf(videoEl) {
    return (
      videoEl.closest("[data-participant-id]") ||
      videoEl.closest("[data-requested-participant-id]") ||
      videoEl.parentElement?.parentElement?.parentElement ||
      null
    );
  }

  function nameOf(tile) {
    if (!tile) return "";
    const selfName = tile.getAttribute("data-self-name");
    if (selfName && selfName.trim()) return selfName.trim();
    const nameEl = tile.querySelector(
      "[data-self-name], [jscontroller] span[dir='auto'], .zWGUib, .XEazBc"
    );
    return nameEl?.textContent?.trim() || "";
  }

  /** Meet labels presentation tiles "Name (Presentation)" / "… is presenting". */
  function looksLikeScreenShare(tile, name) {
    const text = [name, tile?.getAttribute("aria-label")].filter(Boolean).join(" ");
    return /presentation|presenting|screen/i.test(text);
  }

  function participantId(tile) {
    return (
      tile?.getAttribute("data-participant-id") ||
      tile?.getAttribute("data-requested-participant-id") ||
      ""
    );
  }

  // ------------------------------------------------------------------- scan

  function isShowing(videoEl) {
    if (!videoEl.isConnected) return false;
    if (videoEl.videoWidth === 0 || videoEl.videoHeight === 0) return false;
    if (videoEl.getClientRects().length === 0) return false;
    const cs = getComputedStyle(videoEl);
    return cs.display !== "none" && cs.visibility !== "hidden" && cs.opacity !== "0";
  }

  /** key -> source, for every camera / screen share that is on right now. */
  function scan() {
    return PLATFORM.id === "skyroom" ? scanSkyroom() : scanMeet();
  }

  function scanMeet() {
    const found = new Map();
    const seenTracks = new Set();
    let index = 0;
    for (const videoEl of document.querySelectorAll("video")) {
      const stream = videoEl.srcObject;
      if (!(stream instanceof MediaStream)) continue;
      const tracks = stream
        .getVideoTracks()
        .filter((t) => t.readyState === "live" && !t.muted);
      if (tracks.length === 0 || !isShowing(videoEl)) continue;
      if (seenTracks.has(tracks[0].id)) continue;
      seenTracks.add(tracks[0].id);

      const tile = tileOf(videoEl);
      const rawName = nameOf(tile);
      const person = participantId(tile) || rawName || `Source ${++index}`;
      const name = rawName.replace(/\s*\((presentation|presenting)\)\s*$/i, "") || person;
      let kind = looksLikeScreenShare(tile, rawName) ? "screen" : "camera";
      // Same person showing two videos and neither labelled: the second is the share.
      if (kind === "camera" && found.has(`${person}|camera`)) kind = "screen";
      const key = `${person}|${kind}`;
      if (found.has(key)) continue;

      found.set(key, {
        key,
        label: kind === "screen" ? `${name} (screen)` : name,
        tracks,
        trackId: tracks[0].id,
        width: videoEl.videoWidth,
        height: videoEl.videoHeight
      });
    }
    return found;
  }

  // ---------------------------------------------------------------- skyroom
  //
  // Skyroom (asset/app.min.js) builds every video the same way:
  //   webcams:      .video-grid .media-box > .media-player  (name in .media-title)
  //   screen share: .media-block > .media-player            (block icon #shape_laptop,
  //                                                          presenter name as block title)
  //   shared media: .media-block > .media-player            (block icon #shape_slideshow)
  // The <video> gets the WebRTC MediaStream as srcObject. Only the presenter who
  // plays a media file has a plain src URL; that one is captured with captureStream().

  const captured = new WeakMap(); // <video> -> { src, stream }

  /** Live, unmuted video tracks behind a Skyroom <video>, or null. */
  function skyroomTracks(videoEl) {
    let stream = videoEl.srcObject;
    if (!(stream instanceof MediaStream)) {
      const src = videoEl.currentSrc || videoEl.src;
      if (!src || typeof videoEl.captureStream !== "function" || videoEl.paused) return null;
      let cap = captured.get(videoEl);
      if (!cap || cap.src !== src) {
        try {
          cap = { src, stream: videoEl.captureStream() };
        } catch (_) {
          return null; // cross-origin file without CORS: cannot be captured
        }
        captured.set(videoEl, cap);
      }
      stream = cap.stream;
    }
    const tracks = stream.getVideoTracks().filter((t) => t.readyState === "live" && !t.muted);
    return tracks.length ? tracks : null;
  }

  function skyroomBlockKind(block) {
    const icon = block.querySelector(".block-icon use");
    const href = icon?.getAttribute("href") || icon?.getAttribute("xlink:href") || "";
    if (/#shape_slideshow$/.test(href)) return "media";
    return "screen";
  }

  function scanSkyroom() {
    const found = new Map();
    const seenTracks = new Set();
    const names = new Map(); // name -> how many cameras already carry it
    let index = 0;

    for (const videoEl of document.querySelectorAll(".media-player video")) {
      // Skyroom hides blocks when the layout changes, without stopping their
      // streams, so a hidden video still counts as long as it has frames.
      if (!videoEl.isConnected || videoEl.videoWidth === 0 || videoEl.videoHeight === 0) continue;
      const tracks = skyroomTracks(videoEl);
      if (!tracks || seenTracks.has(tracks[0].id)) continue;
      seenTracks.add(tracks[0].id);

      const player = videoEl.closest(".media-player");
      let key, label;
      if (videoEl.closest(".video-grid")) {
        let name = player?.querySelector(".media-title")?.textContent?.trim() || `Camera ${++index}`;
        const n = (names.get(name) || 0) + 1;
        names.set(name, n);
        if (n > 1) name = `${name} (${n})`;
        key = `camera|${name}`;
        label = name;
      } else {
        const block = videoEl.closest(".media-block");
        const kind = block ? skyroomBlockKind(block) : "video";
        if (kind === "media") {
          key = "media";
          label = "Shared media";
        } else if (kind === "screen") {
          key = "screen";
          label = "Screen share";
        } else {
          key = `video|${++index}`;
          label = `Video ${index}`;
        }
      }
      if (found.has(key)) continue;

      found.set(key, {
        key,
        label,
        tracks,
        trackId: tracks[0].id,
        width: videoEl.videoWidth,
        height: videoEl.videoHeight
      });
    }
    return found;
  }

  // ----------------------------------------------------------------- window

  const SVG_NS = "http://www.w3.org/2000/svg";

  function buildLogo(doc) {
    const svg = doc.createElementNS(SVG_NS, "svg");
    svg.setAttribute("viewBox", WSS_LOGO.viewBox);
    svg.setAttribute("class", "wss-logo");
    for (const p of WSS_LOGO.paths) {
      const path = doc.createElementNS(SVG_NS, "path");
      path.setAttribute("d", p.d);
      path.setAttribute("fill", "#FFFFFF");
      if (p.evenodd) {
        path.setAttribute("fill-rule", "evenodd");
        path.setAttribute("clip-rule", "evenodd");
      }
      svg.appendChild(path);
    }
    return svg;
  }

  /** Clean, control-free page in the popup (DOM APIs only: safe under Meet's Trusted Types). */
  function buildWindow(win, label) {
    const doc = win.document;
    while (doc.head.firstChild) doc.head.removeChild(doc.head.firstChild);
    while (doc.body.firstChild) doc.body.removeChild(doc.body.firstChild);
    doc.title = `${PLATFORM.title} - ${label}`; // OBS window capture lists windows by this title

    const style = doc.createElement("style");
    style.textContent = `
      html, body { margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden; background: #000; }
      .placeholder { position: fixed; inset: 0; display: flex; align-items: center;
                     justify-content: center; background: #000; }
      .wss-logo { width: 32vw; max-height: 45vh; }
      video { position: fixed; inset: 0; width: 100vw; height: 100vh; object-fit: contain;
              display: block; pointer-events: none; background: #000; }
      body.off video { display: none; }
    `;
    doc.head.appendChild(style);

    const placeholder = doc.createElement("div");
    placeholder.className = "placeholder";
    placeholder.appendChild(buildLogo(doc));
    doc.body.appendChild(placeholder);

    const video = doc.createElement("video");
    video.autoplay = true;
    video.muted = true;
    video.playsInline = true;
    video.controls = false;
    video.disablePictureInPicture = true;
    doc.body.appendChild(video);

    doc.body.className = "off";
    return video;
  }

  function showVideo(entry, source) {
    if (entry.trackId !== source.trackId) {
      entry.trackId = source.trackId;
      entry.video.srcObject = new MediaStream(source.tracks);
      entry.video.play().catch(() => {});
    }
    entry.win.document.body.className = "";
  }

  function showPlaceholder(entry) {
    entry.win.document.body.className = "off";
    if (entry.trackId !== null) {
      entry.trackId = null;
      // Let go of the old track: Meet may hand it to someone else.
      entry.video.srcObject = null;
    }
  }

  function windowName(key) {
    return `${PLATFORM.id}_obs_` + key.replace(/[^A-Za-z0-9_]/g, "_");
  }

  function openWindow(source, idx) {
    const w = Math.min(Math.max(source.width, 640), 1280);
    const h = Math.min(Math.max(source.height, 360), 720);
    const offset = 60 + (idx % 4) * 50;
    const features = [
      "popup=yes",
      `width=${w}`,
      `height=${h}`,
      `left=${offset}`,
      `top=${offset}`,
      "menubar=no",
      "toolbar=no",
      "location=no",
      "status=no"
    ].join(",");

    // Named after the person → after a page reload, their old window is reused.
    const win = window.open("", windowName(source.key), features);
    if (!win) return false;
    const video = buildWindow(win, source.label);
    windows.set(source.key, { win, label: source.label, video, trackId: null });
    return true;
  }

  // ------------------------------------------------------------------- loop

  function tick() {
    const current = scan();
    for (const [key, entry] of windows) {
      if (entry.win.closed) {
        windows.delete(key);
        continue;
      }
      try {
        const source = current.get(key);
        if (source) showVideo(entry, source);
        else showPlaceholder(entry);
      } catch (_) {
        windows.delete(key); // popup document went away
      }
    }
  }

  function startLoop() {
    if (state.loop) return;
    state.loop = setInterval(tick, 500);
    // Leaving the call: show the logo instead of a frozen frame.
    window.addEventListener("pagehide", () => {
      for (const entry of windows.values()) {
        try {
          if (!entry.win.closed) showPlaceholder(entry);
        } catch (_) {}
      }
    });
  }

  // ------------------------------------------------------------------ click

  const current = scan();
  if (current.size === 0 && windows.size === 0) {
    alert(
      "No active video sources found on this page.\nMake sure at least one camera or screen share is active."
    );
    return;
  }

  let blocked = 0;
  let idx = windows.size;
  for (const source of current.values()) {
    const existing = windows.get(source.key);
    if (existing && !existing.win.closed) continue;
    if (!openWindow(source, idx++)) blocked++;
  }

  startLoop();
  tick();

  if (blocked > 0) {
    alert(
      `Chrome blocked ${blocked} pop-up window(s).\n` +
        `Please click the 'Pop-up blocked' icon in the address bar, select 'Always allow pop-ups and redirects from ${location.hostname}', and click the extension icon again.`
    );
  }
})();
