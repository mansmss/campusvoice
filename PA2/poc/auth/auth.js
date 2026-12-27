(() => {
// Wrapped so that its names do not clash with app.js.
const post = (path, body) => fetch(path, {
  method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)
});
const view = document.currentScript.dataset.view;
if (view !== undefined) {
  document.getElementById('actor').selectedIndex = Number(view);
  document.querySelector('.note').textContent = 'Local prototype · Data is stored in PostgreSQL.';
  document.getElementById('logout').onclick = async () => { await post('/logout', {}); location.reload(); };
}
const form = document.getElementById('auth');
if (form) form.onsubmit = async event => {
  event.preventDefault();
  const action = event.submitter?.value || 'login';
  const response = await post('/' + action, Object.fromEntries(new FormData(form)));
  if (response.ok) location.reload();
  else document.getElementById('error').textContent = (await response.json()).error;
};
})();
