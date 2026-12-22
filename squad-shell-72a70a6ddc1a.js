// Fullscreen belongs to the original document. Keep that document and its
// orientation lock alive, including when a controller supplies no activation.
(() => {
  const home = document.getElementById('coop');
  const back = document.getElementById('solo');
  const owner = window.frameElement?.id === 'fb-view' ? window.frameElement : null;
  if (!owner && home && new URL(home.form.action).origin !== location.origin) return;
  const full = () => document.fullscreenElement || document.webkitFullscreenElement;
  let frame;

  function close() {
    if (!frame) return;
    frame.contentWindow.dispatchEvent(new Event('fb-leave'));
    frame.remove();
    frame = null;
    const screen = document.getElementById(home ? 'game' : 'entry');
    screen.style.removeProperty('visibility');
    screen.inert = !!(home && document.body.classList.contains('turn-needed'));
    window.dispatchEvent(new Event('fb-resume'));
    (home || back).focus({ preventScroll: true });
  }

  function open(url) {
    if (frame) return;
    const screen = document.getElementById(home ? 'game' : 'entry');
    screen.inert = true;
    screen.style.visibility = 'hidden';
    frame = document.createElement('iframe');
    frame.id = 'fb-view';
    frame.title = home ? (home.form.action.includes('duo.html') ? '單機雙人' : '聯合作戰') : 'FERROBLOOM';
    frame.allow = home?.form.action.includes('duo.html') ? 'gamepad; autoplay; fullscreen' : 'microphone; gamepad; autoplay; clipboard-write; web-share; fullscreen';
    frame.style.cssText =
      'position:fixed;inset:0;width:100%;height:100%;border:0;z-index:2147483647;background:#0b1119';
    frame.addEventListener(
      'fb-return',
      () => {
        if (history.state?.fbView) history.back();
        else close();
      },
      { once: true },
    );
    frame.src = url;
    document.body.append(frame);
    frame.focus();
  }

  function switchView(event) {
    if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    if (owner) {
      event.preventDefault();
      owner.dispatchEvent(new Event('fb-return'));
      return;
    }
    // An invitation can open the lobby as a standalone document. Its normal
    // link also serves installations that host the two clients separately.
    if (back && (!full() || new URL(back.href).origin !== location.origin)) return;
    event.preventDefault();
    if (frame) return;
    const url = new URL(home ? home.form.action : './', location.href);
    history.pushState({ fbView: true }, '', url);
    open(url);
  }

  if (home) {
    home.form.addEventListener('submit', switchView);
    if (owner) {
      const doc = owner.ownerDocument;
      document.getElementById('full').addEventListener(
        'click',
        (event) => {
          event.stopImmediatePropagation();
          if (doc.fullscreenElement || doc.webkitFullscreenElement)
            (doc.exitFullscreen || doc.webkitExitFullscreen).call(doc);
          else
            (doc.documentElement.requestFullscreen || doc.documentElement.webkitRequestFullscreen).call(
              doc.documentElement,
            );
        },
        true,
      );
    }
  } else if (back) {
    back.addEventListener('click', switchView);
    document.querySelector('#entry .brand').addEventListener('click', switchView);
  }
  if (!owner) {
    // Reloading an invitation restores the URL but creates a new document.
    if (history.state?.fbView) history.replaceState(null, '', location.href);
    window.addEventListener('popstate', (event) => {
      if (event.state?.fbView) open(location.href);
      else close();
    });
  }
})();
