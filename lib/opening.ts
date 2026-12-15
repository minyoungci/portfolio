/**
 * The room opening on the home page (components/Opening.tsx).
 *
 * Two pre-rendered clips from the Blender scene: `intro` glides from the doorway to the desk and
 * ends on the waiting shot; `enter` pushes into the monitor until its screen fills the frame.
 * The last frame of `enter` is the home page itself, so the overlay can fade away onto the real page.
 */

/** Days before a returning visitor sees the opening again. */
export const OPENING_REPLAY_DAYS = 7
export const OPENING_STORAGE_KEY = 'mk-opening-seen'
/** Give up and show the page if the first clip has not started by then (slow network, blocked autoplay). */
export const OPENING_START_TIMEOUT_MS = 4000

export const OPENING_ASSETS = {
  first: '/opening/first.jpg',
  idle: '/opening/idle.jpg',
  clips: {
    1920: { intro: '/opening/1920/intro.mp4', enter: '/opening/1920/enter.mp4' },
    1280: { intro: '/opening/1280/intro.mp4', enter: '/opening/1280/enter.mp4' },
  },
} as const

/**
 * Runs inline in <head> before first paint. It only adds <html data-opening="on">; the CSS and
 * the Opening component take it from there. Anything unusual means no opening: a page other than
 * "/", a deep link (#section), reduced motion, a small or short screen, data saver, or a visit
 * within the last OPENING_REPLAY_DAYS. `/?opening` forces it (the "Replay opening" link).
 */
export const OPENING_BOOT_SCRIPT = `(function(){try{
var d=document.documentElement,l=window.location;
if(l.pathname!=='/')return;
var force=/[?&]opening\\b/.test(l.search);
if(!force){
if(l.hash)return;
if(window.matchMedia('(prefers-reduced-motion: reduce)').matches)return;
if(window.innerWidth<900||window.innerHeight<520)return;
var c=navigator.connection;if(c&&(c.saveData||/2g/.test(c.effectiveType||'')))return;
var t=+localStorage.getItem('${OPENING_STORAGE_KEY}')||0;
if(Date.now()-t<${OPENING_REPLAY_DAYS}*864e5)return;
}
d.setAttribute('data-opening','on');
if('scrollRestoration' in history)history.scrollRestoration='manual';
}catch(e){}})();`
