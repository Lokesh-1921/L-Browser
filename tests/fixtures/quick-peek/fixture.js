// Copyright 2026 Lokesh. Original contributions: all rights reserved.
const result = document.querySelector('#result');
document.querySelector('#location').onclick = () => navigator.geolocation.getCurrentPosition(
    () => result.textContent = 'Location granted; coordinates intentionally not displayed or sent.',
    () => result.textContent = 'Location denied or unavailable.');
document.querySelector('#popup').onclick = () => window.open('/popup', 'peek-fixture-child', 'width=480,height=360');
document.querySelector('#fullscreen').onclick = () => document.querySelector('#surface').requestFullscreen();

const protect = event => { event.preventDefault(); event.returnValue = ''; };
document.querySelector('#protect').onchange = event => {
  if (event.target.checked) window.addEventListener('beforeunload', protect);
  else window.removeEventListener('beforeunload', protect);
};
document.querySelector('#set-marker').onclick = () => {
  document.cookie = 'l_browser_peek_fixture=synthetic; path=/; SameSite=Lax';
  result.textContent = 'Synthetic marker set locally.';
};
document.querySelector('#read-marker').onclick = () => {
  result.textContent = document.cookie.split(';').some(value => value.trim().startsWith('l_browser_peek_fixture='))
      ? 'Synthetic marker present.' : 'No synthetic marker.';
};
