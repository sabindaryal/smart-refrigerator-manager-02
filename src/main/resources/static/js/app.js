let allFoods = [];
let currentLanguage = 'ja';
let wasteTotal = 0;
let expiryRows = [];
const text = key => (window.appMessages?.[currentLanguage] || {})[key] || key;
const unitKeys = { piece:'unitPiece', pack:'unitPack', loaf:'unitLoaf', kg:'unitKg', g:'unitG', l:'unitL', ml:'unitMl', portion:'unitPortion', bottle:'unitBottle', carton:'unitCarton', bag:'unitBag' };

document.addEventListener('DOMContentLoaded', () => {
  currentLanguage = localStorage.getItem('fridge-language') || 'ja';
  checkLoginStatus();
  populateUnitSelect(document.getElementById('addUnit'));
  populateUnitSelect(document.getElementById('shoppingUnit'));
  updateStorageHelp();
  document.getElementById('storageType')?.addEventListener('change', updateStorageHelp);
  document.getElementById('foodName')?.addEventListener('input', () => { updateStorageHelp(); suggestUnitFromName(); });
  document.getElementById('category')?.addEventListener('change', () => { updateStorageHelp(); suggestUnitFromName(); });
  document.getElementById('addUnit')?.addEventListener('change', event => { event.target.dataset.userSelected = 'true'; });
  document.getElementById('dialogClose')?.addEventListener('click', () => document.getElementById('appDialog').close('cancel'));
  document.getElementById('dialogCancel')?.addEventListener('click', () => document.getElementById('appDialog').close('cancel'));
  document.getElementById('profileToggle')?.addEventListener('click', toggleProfile);
  document.getElementById('profileForm')?.addEventListener('submit', saveProfile);
  document.getElementById('preferenceForm')?.addEventListener('submit', savePreferences);
  document.getElementById('shoppingForm')?.addEventListener('submit', addShoppingItem);
  document.getElementById('shareForm')?.addEventListener('submit', shareHousehold);
  document.getElementById('languageSelect')?.addEventListener('change', async event => {
    currentLanguage = event.target.value;
    populateUnitSelect(document.getElementById('addUnit'));
    updateStorageHelp();
    const profileLanguage = document.getElementById('profileLanguage');
    if (profileLanguage) profileLanguage.value = currentLanguage;
    await saveProfile();
    await refreshLocalizedData();
  });
  document.getElementById('profileLanguage')?.addEventListener('change', event => {
    document.getElementById('languageSelect').value = event.target.value;
    currentLanguage = event.target.value;
    window.applyLanguage?.(currentLanguage);
    populateUnitSelect(document.getElementById('addUnit'));
    updateStorageHelp();
    displayFoods(allFoods);
    loadSuggestions();
  });
});

async function api(url, options = {}) {
  const headers = { ...(options.headers || {}) };
  const token = document.querySelector('meta[name="_csrf"]')?.content;
  const csrfHeader = document.querySelector('meta[name="_csrf_header"]')?.content;
  if (token && csrfHeader) headers[csrfHeader] = token;
  return fetch(url, { ...options, headers });
}

async function checkLoginStatus() {
  try {
    const response = await api('/api/auth/status');
    const data = await response.json();
    const loggedIn = data.isLoggedIn;
    const userInfo = document.getElementById('user-info');
    if (userInfo) userInfo.style.display = loggedIn ? 'flex' : 'none';
    const loginLink = document.getElementById('loginLink');
    if (loginLink) loginLink.style.display = loggedIn ? 'none' : 'block';
    const addPanel = document.getElementById('add-form-container');
    if (addPanel) addPanel.style.display = loggedIn ? 'block' : 'none';
    if (!loggedIn) return displayFoods([]);
    document.getElementById('display-username').textContent = data.username;
    await loadProfile();
    await loadHouseholdMembers();
    await Promise.all([loadFoods(), loadSuggestions(), loadWasteHistory(), loadShoppingList(), loadExpiryAlerts(), loadWasteInsights()]);
  } catch (error) {
    console.error('Could not load account state', error);
    displayFoods([]);
  }
}

async function handleLogout() {
  const result = await showDialog({ eyebrow:'confirmAction', title:'logoutTitle', message:'logoutMessage', confirm:'confirm' });
  if (!result?.confirmed) return;
  try { const response = await api('/logout', { method: 'POST' }); if (response.ok) location.href = '/login'; else showToast('saveError','error'); }
  catch (error) { console.error(error); showToast('networkError','error'); }
}

function populateUnitSelect(select, selected = select?.value || 'piece') {
  if (!select) return;
  select.innerHTML = Object.entries(unitKeys).map(([value, key]) => `<option value="${value}">${escapeHtml(text(key))}</option>`).join('');
  select.value = unitKeys[selected] ? selected : 'piece';
}

function suggestUnitFromName() {
  const name = (document.getElementById('foodName')?.value || '').toLowerCase();
  const unit = document.getElementById('addUnit');
  if (!unit || unit.dataset.userSelected === 'true') return;
  const category = document.getElementById('category')?.value || '';
  let suggestion = 'piece';
  if (/\b(ml|millilitre|milliliter)s?\b/.test(name)) suggestion = 'ml';
  else if (/\b(kg|kilogram)s?\b/.test(name)) suggestion = 'kg';
  else if (/\b(g|gram)s?\b/.test(name)) suggestion = 'g';
  else if (/\b(l|ltr|litre|liter)s?\b/.test(name) || /\b(milk|juice)\b|牛乳|ジュース|ミルク/.test(name)) suggestion = 'l';
  else if (/\b(pack|packet|bag)\b/.test(name)) suggestion = /\bbag\b/.test(name) ? 'bag' : 'pack';
  else if (/\b(bottle)\b/.test(name)) suggestion = 'bottle';
  else if (/\b(carton)\b/.test(name)) suggestion = 'carton';
  else if (/\bbread\b|パン/.test(name)) suggestion = /\b(pack|packet)\b/.test(name) ? 'pack' : 'loaf';
  else if (category === 'パン・ご飯' && /\brice\b|ご飯|ごはん|米/.test(name)) suggestion = 'kg';
  unit.value = suggestion;
}

function unitName(unit) { return text(unitKeys[unit] || 'unitPiece'); }

function showToast(messageKey, kind = 'success') {
  const region = document.getElementById('toastRegion');
  if (!region) return;
  const toast = document.createElement('div');
  toast.className = `toast toast-${kind}`;
  toast.setAttribute('role', kind === 'error' ? 'alert' : 'status');
  toast.innerHTML = `<span class="toast-icon">${kind === 'error' ? '!' : '✓'}</span><span>${escapeHtml(text(messageKey))}</span><button type="button" class="toast-dismiss" aria-label="${escapeHtml(text('close'))}">×</button>`;
  toast.querySelector('.toast-dismiss').addEventListener('click', () => toast.remove());
  region.appendChild(toast);
  window.setTimeout(() => toast.remove(), 4200);
}

function showDialog({ eyebrow = 'confirmAction', title, message = '', confirm = 'confirm', fields = '', danger = false }) {
  const dialog = document.getElementById('appDialog');
  const confirmButton = document.getElementById('dialogConfirm');
  document.getElementById('dialogEyebrow').textContent = text(eyebrow);
  document.getElementById('dialogTitle').textContent = text(title);
  document.getElementById('dialogMessage').textContent = text(message);
  document.getElementById('dialogFields').innerHTML = fields;
  document.getElementById('dialogCancel').textContent = text('cancel');
  confirmButton.textContent = text(confirm);
  confirmButton.classList.toggle('danger-button', danger);
  return new Promise(resolve => {
    let settled = false;
    let dialogResult = null;
    const finish = value => { if (settled) return; settled = true; dialog.removeEventListener('close', onClose); resolve(value); };
    const onClose = () => finish(dialogResult);
    dialog.addEventListener('close', onClose);
    confirmButton.onclick = () => {
      const controls = [...document.getElementById('dialogFields').querySelectorAll('input,select,textarea')];
      const invalid = controls.find(control => !control.checkValidity());
      if (invalid) { invalid.reportValidity(); return; }
      const values = Object.fromEntries(controls.map(control => [control.name, control.value]));
      dialogResult = { confirmed:true, values };
      dialog.close('confirm');
    };
    dialog.showModal();
    document.getElementById('dialogFields').querySelector('input,select,textarea')?.focus();
  });
}

function storageGuidance(food) {
  const name = (food.name || '').toLowerCase();
  if (food.storageType === 'cooked') return /rice|ご飯|ごはん|米/.test(name) ? 'storageRiceNote' : 'storageCookedNote';
  if (/milk|juice|牛乳|ジュース|ミルク/.test(name)) return 'storageDrinkNote';
  return 'storageFreshNote';
}

function updateStorageHelp() {
  const type = document.getElementById('storageType')?.value || 'fresh';
  const key = storageGuidance({ name:document.getElementById('foodName')?.value || '', storageType:type });
  const help = document.getElementById('storageHelp');
  if (!help) return;
  help.innerHTML = `<span class="storage-tip-mark">⌂</span><span>${escapeHtml(text(key))}${type === 'cooked' ? ` <a href="https://www.food.gov.uk/food-safety-hygiene/safe-methods-of-cooking/cooking-your-food" target="_blank" rel="noopener noreferrer">${escapeHtml(text('storageSource'))}</a>` : ''}</span>`;
}

async function loadFoods() {
  try {
    const response = await api('/api/foods');
    if (!response.ok) throw new Error(String(response.status));
    allFoods = await response.json();
    displayFoods(allFoods);
  } catch (error) { console.error('Unable to load inventory', error); }
}

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, char => ({ '&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;' })[char]);
}

function categoryName(value) {
  const keys = { '野菜':'vegetables', '肉・魚':'meatFish', '調味料':'condiments', '乳製品':'dairy', 'パン・ご飯':'breadRice', '果物':'fruit', 'その他':'other' };
  return text(keys[value]) || value || text('other');
}

function storageCardMarkup(food) {
  const cooked = food.storageType === 'cooked';
  const key = storageGuidance(food);
  const source = cooked ? ` <a href="https://www.food.gov.uk/food-safety-hygiene/safe-methods-of-cooking/cooking-your-food" target="_blank" rel="noopener noreferrer">${escapeHtml(text('storageSource'))}</a>` : '';
  const stateSelect = `<label class="storage-state-select"><span class="sr-only">${escapeHtml(text('storageType'))}</span><select aria-label="${escapeHtml(text('storageType'))}" onchange="updateFoodInfo(${food.id},{storageType:this.value})"><option value="fresh" ${!cooked ? 'selected' : ''}>${escapeHtml(text('freshFood'))}</option><option value="cooked" ${cooked ? 'selected' : ''}>${escapeHtml(text('cookedFood'))}</option></select></label>`;
  return `<div class="food-storage-tip"><div class="storage-tip-head"><strong>${escapeHtml(text('storageAdvice'))}</strong>${stateSelect}</div><p>${escapeHtml(text(key))}${source}</p></div>`;
}

function localizedStatus(food) {
  if (currentLanguage !== 'en') return food.statusMessage;
  const today = new Date(); today.setHours(0, 0, 0, 0);
  const expiry = new Date(`${food.expiryDate}T00:00:00`);
  const days = Math.ceil((expiry - today) / 86400000);
  if (days <= 0) return text('expired');
  if (days <= 3) return `${text('useWithin')} ${days} ${text('days')}`;
  return `${days} ${text('daysLeft')}`;
}

function updateSummary() {
  document.getElementById('totalCount').textContent = allFoods.length;
  document.getElementById('expiringCount').textContent = allFoods.filter(food => ['warning', 'danger'].includes(food.status)).length;
  document.getElementById('wasteCount').textContent = wasteTotal;
}

function displayFoods(foods) {
  const list = document.getElementById('foodList');
  if (!list) return;
  list.innerHTML = '';
  updateSummary();
  if (!foods.length) {
    list.innerHTML = `<div class="empty-state"><span class="empty-icon">✳</span><p>${escapeHtml(text('emptyInventory'))}</p></div>`;
    return;
  }
  foods.forEach(food => {
    const card = document.createElement('article');
    card.className = `food-card ${escapeHtml(food.status)}`;
    const status = food.quantity <= 0 ? text('outOfStock') : localizedStatus(food);
    card.innerHTML = `
      <div class="food-card-top"><span class="category-badge">${escapeHtml(categoryName(food.category))}</span>
        <label class="check-label"><input type="checkbox" ${food.needsRestock ? 'checked' : ''} onchange="updateFoodInfo(${food.id},{needsRestock:this.checked})"><span>${escapeHtml(text('restock'))}</span></label>
      </div>
      <h3>${escapeHtml(food.name)}</h3>
      ${storageCardMarkup(food)}
      <p class="food-status"><span class="status-dot"></span><strong>${escapeHtml(status)}</strong></p>
      <div class="food-meta"><span>${escapeHtml(text('expiry'))}</span><strong>${escapeHtml(food.expiryDate)}</strong></div>
      <div class="food-date-edit"><label for="input-date-${food.id}">${escapeHtml(text('newExpiry'))}</label><div class="date-edit-controls"><input type="date" id="input-date-${food.id}" aria-label="${escapeHtml(text('newExpiry'))}"><button class="quiet-button" onclick="manualDateUpdate(${food.id})">${escapeHtml(text('update'))}</button></div></div>
      <div class="food-card-bottom"><div class="quantity-edit"><label class="quantity-label" for="quantity-${food.id}">${escapeHtml(text('quantity'))}</label><div class="quantity-input-wrap compact"><input type="number" id="quantity-${food.id}" value="${food.quantity}" min="0" step="0.001" onchange="updateFoodInfo(${food.id},{quantity:Number(this.value)})"><select aria-label="${escapeHtml(text('unit'))}" onchange="updateFoodInfo(${food.id},{unit:this.value})">${Object.entries(unitKeys).map(([value,key]) => `<option value="${value}" ${value === (food.unit || 'piece') ? 'selected' : ''}>${escapeHtml(text(key))}</option>`).join('')}</select></div></div>
        <div class="food-actions"><button class="use-button" onclick="consumeFood(${food.id},${Number(food.quantity)})">${escapeHtml(text('useSome'))}</button><button class="waste-button" onclick="recordWaste(${food.id},${Number(food.quantity)})">${escapeHtml(text('markWaste'))}</button><button class="remove-button" onclick="deleteFood(${food.id})" aria-label="${escapeHtml(text('remove'))}">×</button></div>
      </div>`;
    list.appendChild(card);
  });
}

function filterFoods() {
  const query = (document.getElementById('searchInput')?.value || '').toLowerCase();
  const filters = {
    restock: document.getElementById('filterRestock').checked,
    noStock: document.getElementById('filterNoStock').checked,
    warning: document.getElementById('filterWarning').checked,
    danger: document.getElementById('filterDanger').checked
  };
  const active = Object.values(filters).some(Boolean);
  const category = document.getElementById('categoryFilter')?.value || '';
  const shown = allFoods.filter(food => {
    const matchesText = (food.name || '').toLowerCase().includes(query) || categoryName(food.category).toLowerCase().includes(query);
    const matchesFilter = !active || (filters.restock && food.needsRestock) || (filters.noStock && food.quantity <= 0) || (filters.warning && food.status === 'warning') || (filters.danger && food.status === 'danger');
    return matchesText && matchesFilter && (!category || food.category === category);
  });
  const sort = document.getElementById('sortOrder')?.value || 'expiry';
  shown.sort((a,b) => sort === 'name' ? a.name.localeCompare(b.name) : sort === 'quantity' ? Number(a.quantity)-Number(b.quantity) : String(a.expiryDate).localeCompare(String(b.expiryDate)));
  displayFoods(shown);
}

async function addFood() {
  const name = document.getElementById('foodName').value.trim();
  const quantity = Number(document.getElementById('addQuantity').value);
  const expiryDate = document.getElementById('expiryDate').value;
  if (!name || !expiryDate || !Number.isFinite(quantity) || quantity <= 0) return showToast('validFood','error');
  try {
    const response = await api('/api/foods', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ name, quantity, unit:document.getElementById('addUnit').value, storageType:document.getElementById('storageType').value, expiryDate, category:document.getElementById('category').value }) });
    if (!response.ok) return showToast('saveError','error');
    document.getElementById('foodName').value = '';
    document.getElementById('expiryDate').value = '';
    document.getElementById('addQuantity').value = 1;
    document.getElementById('addUnit').value = 'piece';
    document.getElementById('addUnit').dataset.userSelected = 'false';
    document.getElementById('storageType').value = 'fresh';
    updateStorageHelp();
    await loadFoods();
    showToast('foodAdded');
  } catch (error) { showToast('networkError','error'); }
}

async function updateFoodInfo(id, update) {
  if (update.quantity !== undefined && (!Number.isFinite(Number(update.quantity)) || update.quantity < 0)) return showToast('quantityError','error');
  try {
    const response = await api(`/api/foods/${id}`, { method:'PATCH', headers:{'Content-Type':'application/json'}, body:JSON.stringify(update) });
    if (response.ok) { await loadFoods(); showToast('foodUpdated'); } else showToast('saveError','error');
  } catch (error) { console.error(error); showToast('networkError','error'); }
}

async function deleteFood(id) {
  const result = await showDialog({ eyebrow:'confirmAction', title:'removeTitle', message:'removeMessage', confirm:'remove', danger:true });
  if (!result?.confirmed) return;
  try {
    const response = await api(`/api/foods/${id}`, { method:'DELETE' });
    if (response.ok) { await loadFoods(); showToast('foodRemoved'); } else showToast('saveError','error');
  } catch (error) { showToast('networkError','error'); }
}

async function consumeFood(id, max) {
  const food = allFoods.find(item => item.id === id);
  if (!food) return;
  const fields = `<label class="field"><span>${escapeHtml(text('consumeAmount'))} (${escapeHtml(unitName(food.unit || 'piece'))})</span><input type="number" name="quantity" min="0.001" max="${Number(max)}" step="0.001" value="1" required></label>`;
  const result = await showDialog({ eyebrow:'useSome', title:'consumeTitle', message:food.name, confirm:'useSome', fields });
  if (!result?.confirmed) return;
  const quantity = Number(result.values.quantity);
  if (!Number.isFinite(quantity) || quantity <= 0 || quantity > max) return showToast('amountInvalid','error');
  try {
    const response = await api(`/api/foods/${id}/consume`, { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ quantity }) });
    if (response.ok) { await loadFoods(); showToast('consumed'); } else showToast('saveError','error');
  } catch (error) { showToast('networkError','error'); }
}

async function manualDateUpdate(id) {
  const date = document.getElementById(`input-date-${id}`).value;
  if (!date) return showToast('dateRequired','error');
  await updateFoodInfo(id, { expiryDate:date });
}

async function recordWaste(id, max) {
  const food = allFoods.find(item => item.id === id);
  if (!food) return;
  const fields = `<label class="field"><span>${escapeHtml(text('wasteAmount'))} (${escapeHtml(unitName(food.unit || 'piece'))})</span><input type="number" name="quantity" min="0.001" max="${Number(max)}" step="0.001" value="${Number(max)}" required></label><label class="field"><span>${escapeHtml(text('wasteReasonLabel'))}</span><select name="reason"><option value="Expired">${escapeHtml(text('reasonExpired'))}</option><option value="Spoiled">${escapeHtml(text('reasonSpoiled'))}</option><option value="Other">${escapeHtml(text('reasonOther'))}</option></select></label>`;
  const result = await showDialog({ eyebrow:'trackWaste', title:'wasteTitle', message:food.name, confirm:'markWaste', fields });
  if (!result?.confirmed) return;
  const quantity = Number(result.values.quantity);
  if (!Number.isFinite(quantity) || quantity <= 0 || quantity > max) return showToast('amountInvalid','error');
  try {
    const response = await api(`/api/foods/${id}/waste`, { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ quantity, reason:result.values.reason }) });
    if (response.ok) { await Promise.all([loadFoods(), loadWasteHistory(), loadWasteInsights()]); showToast('wasteRecorded'); } else showToast('saveError','error');
  } catch (error) { showToast('networkError','error'); }
}

async function loadWasteHistory() {
  try {
    const response = await api('/api/waste');
    if (!response.ok) return;
    const rows = await response.json();
    wasteTotal = rows.length;
    updateSummary();
    const list = document.getElementById('wasteHistory');
    list.innerHTML = rows.length ? rows.map(row => `
      <div class="history-item"><span class="history-mark">↘</span><div class="history-copy"><strong>${escapeHtml(row.foodName)}</strong><span>${escapeHtml(wasteReasonName(row.reason))} · ${new Date(row.recordedAt).toLocaleDateString(currentLanguage === 'ja' ? 'ja-JP' : 'en-GB')}</span></div><b>−${escapeHtml(row.quantity)} ${escapeHtml(unitName(row.unit || 'piece'))}</b></div>`).join('') : `<div class="empty-history">${escapeHtml(text('noWaste'))}</div>`;
  } catch (error) { console.error(error); }
}

async function loadExpiryAlerts() {
  try {
    const response = await api('/api/expiry-alerts'); if (!response.ok) return;
    expiryRows = await response.json();
    const list = document.getElementById('expiryAlerts');
    list.innerHTML = expiryRows.length ? expiryRows.map(food => `<div class="history-item"><span class="history-mark">◷</span><div class="history-copy"><strong>${escapeHtml(food.name)}</strong><span>${escapeHtml(food.expiryDate)}</span></div><b>${escapeHtml(food.quantity)} ${escapeHtml(unitName(food.unit || 'piece'))}</b></div>`).join('') : `<div class="empty-history">${escapeHtml(text('noExpiryAlerts'))}</div>`;
  } catch (error) { console.error(error); }
}

async function loadShoppingList() {
  try {
    const response = await api('/api/shopping-list'); if (!response.ok) return;
    const rows = await response.json(); const list = document.getElementById('shoppingList');
    list.innerHTML = rows.length ? rows.map(item => `<div class="shopping-row ${item.purchased ? 'purchased' : ''}"><label><input type="checkbox" ${item.purchased ? 'checked' : ''} onchange="toggleShoppingItem(${item.id},this.checked)"><span>${escapeHtml(item.name)} · ${escapeHtml(item.quantity)} ${escapeHtml(unitName(item.unit || 'piece'))}</span></label><button class="remove-button" aria-label="${escapeHtml(text('remove'))}" onclick="deleteShoppingItem(${item.id})">×</button></div>`).join('') : `<div class="empty-history">${escapeHtml(text('shoppingEmpty'))}</div>`;
  } catch (error) { console.error(error); }
}

async function addShoppingItem(event) {
  event.preventDefault();
  const name = document.getElementById('shoppingName').value.trim(); const quantity = Number(document.getElementById('shoppingQuantity').value);
  if (!name || !Number.isFinite(quantity) || quantity <= 0) return showToast('amountInvalid','error');
  const unit = document.getElementById('shoppingUnit').value;
  const response = await api('/api/shopping-list',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name,quantity,unit})});
  if (response.ok) { event.target.reset(); document.getElementById('shoppingQuantity').value = 1; document.getElementById('shoppingUnit').value='piece'; await loadShoppingList(); }
  else showToast('saveError','error');
}
async function toggleShoppingItem(id,purchased) { const response=await api(`/api/shopping-list/${id}`,{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({purchased})}); if(response.ok) await loadShoppingList(); }
async function deleteShoppingItem(id) { const response=await api(`/api/shopping-list/${id}`,{method:'DELETE'}); if(response.ok) await loadShoppingList(); }
async function addRestockItems() {
  const needed = allFoods.filter(food => food.needsRestock);
  for (const food of needed) await api('/api/shopping-list',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:food.name,quantity:food.quantity,unit:food.unit})});
  await loadShoppingList();
}

async function loadWasteInsights() {
  try {
    const response=await api('/api/waste/insights'); if(!response.ok)return; const data=await response.json();
    const groups=Object.entries(data.byCategory||{}).sort((a,b)=>b[1]-a[1]);
    document.getElementById('wasteInsights').innerHTML=`<div class="insight-total"><strong>${data.eventCount}</strong><span>${escapeHtml(text('wasteEvents'))}</span></div>${groups.length?groups.map(([category,count])=>`<div class="insight-bar-row"><span>${escapeHtml(categoryName(category))}</span><span class="insight-bar"><i style="width:${Math.max(8,100*count/Math.max(1,groups[0][1]))}%"></i></span><b>${count}</b></div>`).join(''):`<div class="empty-history">${escapeHtml(text('noWaste'))}</div>`}`;
  } catch(error){console.error(error);}
}
async function loadHouseholdMembers() {
  try { const response=await api('/api/household/members'); if(!response.ok)return; const rows=await response.json(); document.getElementById('householdMembers').innerHTML=rows.length?rows.map(member=>`<div class="shopping-row"><span>${escapeHtml(member.username)} · ${escapeHtml(member.email)}</span><button class="remove-button" aria-label="${escapeHtml(text('remove'))}" onclick="revokeHousehold('${escapeHtml(member.email)}')">×</button></div>`).join(''):`<div class="empty-history">${escapeHtml(text('noHouseholdMembers'))}</div>`; } catch(error){console.error(error);}
}
async function shareHousehold(event) {
  event.preventDefault(); const email=document.getElementById('shareEmail').value.trim();
  const response=await api('/api/household/members',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({email})});
  if(response.ok){event.target.reset();await loadHouseholdMembers();showToast('householdShared');}else showToast('shareError','error');
}
async function revokeHousehold(email) {
  const response=await api('/api/household/members',{method:'DELETE',headers:{'Content-Type':'application/json'},body:JSON.stringify({email})});
  if(response.ok){await Promise.all([loadHouseholdMembers(),loadFoods(),loadWasteHistory(),loadSuggestions()]);showToast('householdRevoked');}
}

function wasteReasonName(reason) {
  const keys = { Expired:'reasonExpired', Spoiled:'reasonSpoiled', Other:'reasonOther' };
  return text(keys[reason] || reason);
}

async function loadSuggestions() {
  try {
    const response = await api('/api/menu-suggestions');
    if (!response.ok) return;
    const rows = await response.json();
    const list = document.getElementById('suggestions');
    list.innerHTML = rows.length ? rows.map((item, index) => `
      <article class="suggestion-item"><div class="suggestion-line"><span class="suggestion-rank">0${index + 1}</span><div class="suggestion-copy"><div class="suggestion-heading"><strong>${escapeHtml(text(item.name))}</strong><span>${item.matchPercent}%</span></div><p>${escapeHtml(text(item.description))}</p><small>${escapeHtml(text('uses'))}: ${item.matchingIngredients.map(escapeHtml).join(', ')} · ${item.minutes} ${escapeHtml(text('minutes'))}</small></div></div></article>`).join('') : `<div class="empty-history">${escapeHtml(text('noSuggestions'))}</div>`;
  } catch (error) { console.error(error); }
}

function toggleProfile() {
  const panel = document.getElementById('profilePanel');
  panel.hidden = !panel.hidden;
  if (!panel.hidden) document.getElementById('displayName').focus();
}

async function loadProfile() {
  try {
    const response = await api('/api/profile');
    if (!response.ok) return;
    const profile = await response.json();
    document.getElementById('displayName').value = profile.displayName || profile.username;
    document.getElementById('profileEmail').value = profile.email || '';
    document.getElementById('reminderDays').value = profile.expiryReminderDays ?? 3;
    document.getElementById('dietaryPreference').value = profile.dietaryPreference || '';
    document.getElementById('allergies').value = profile.allergies || '';
    document.getElementById('servings').value = profile.servings ?? 2;
    document.getElementById('maxMinutes').value = profile.maxCookingMinutes ?? 60;
    const pendingLanguage = localStorage.getItem('fridge-language-pending');
    const language = pendingLanguage || profile.preferredLanguage || 'ja';
    document.getElementById('profileLanguage').value = language;
    document.getElementById('languageSelect').value = language;
    currentLanguage = language;
    window.applyLanguage?.(language);
    populateUnitSelect(document.getElementById('addUnit'));
    updateStorageHelp();
    if (pendingLanguage) {
      const saved = await api('/api/profile', { method:'PATCH', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ displayName:profile.displayName || profile.username, preferredLanguage:language }) });
      if (saved.ok) localStorage.removeItem('fridge-language-pending');
    }
  } catch (error) { console.error('Could not load profile', error); }
}

async function savePreferences(event) {
  event?.preventDefault();
  const payload={expiryReminderDays:Number(document.getElementById('reminderDays').value),dietaryPreference:document.getElementById('dietaryPreference').value,allergies:document.getElementById('allergies').value,servings:Number(document.getElementById('servings').value),maxCookingMinutes:Number(document.getElementById('maxMinutes').value)};
  const response=await api('/api/profile/preferences',{method:'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  if(response.ok){await Promise.all([loadExpiryAlerts(),loadSuggestions()]);showToast('preferencesSaved');}else showToast('saveError','error');
}

async function saveProfile(event) {
  if (event?.preventDefault) event.preventDefault();
  const displayName = document.getElementById('displayName').value;
  const preferredLanguage = document.getElementById('profileLanguage').value;
  const response = await api('/api/profile', { method:'PATCH', headers:{'Content-Type':'application/json'}, body:JSON.stringify({ displayName, preferredLanguage }) });
  if (response.ok) {
    localStorage.setItem('fridge-language', preferredLanguage);
    localStorage.removeItem('fridge-language-pending');
    document.getElementById('languageSelect').value = preferredLanguage;
    currentLanguage = preferredLanguage;
    window.applyLanguage?.(preferredLanguage);
    if (event) showToast('profileSaved');
  } else if (event) showToast('saveError','error');
}

async function refreshLocalizedData() {
  displayFoods(allFoods);
  await Promise.all([loadSuggestions(), loadWasteHistory()]);
}
