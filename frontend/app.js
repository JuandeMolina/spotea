const statusNode = document.querySelector('#status');
const healthButton = document.querySelector('#health-button');
const mobileGroupForm = document.querySelector('#mobile-group-action-form');
const mobileGroupInput = document.querySelector('#mobile-group-input');
const mobileGroupModeTitle = document.querySelector('#mobile-group-mode-title');
const groupCardAlert = document.querySelector('#group-card-alert');
const joinButton = document.querySelector('#mobile-join-button');
const toggleCreateButton = document.querySelector('#mobile-toggle-create-button');
const newSpoteoForm = document.querySelector('#new-spoteo-form');
const backButton = document.querySelector('#back-button');
const homeScreen = document.querySelector('#home-screen');
const groupScreen = document.querySelector('#group-screen');
const groupNameNode = document.querySelector('#group-name');
const groupCodeNode = document.querySelector('#group-code');
const spoteoList = document.querySelector('#spoteo-list');
const emptySpoteos = document.querySelector('#empty-spoteos');

function showStatus(message) {
  if (statusNode) {
    statusNode.textContent = message;
  }
}

function showGroupCardAlert(message) {
  if (!groupCardAlert) return;
  groupCardAlert.textContent = message;
  groupCardAlert.classList.remove('hidden');
}

function clearGroupCardAlert() {
  if (!groupCardAlert) return;
  groupCardAlert.textContent = '';
  groupCardAlert.classList.add('hidden');
}

function setActiveGroup(group) {
  if (!group) return;
  homeScreen.classList.add('hidden');
  groupScreen.classList.remove('hidden');
  groupNameNode.textContent = group.name;
  groupCodeNode.textContent = group.code;
  renderSpoteos(group.spoteos || []);
}

function clearGroupView() {
  homeScreen.classList.remove('hidden');
  groupScreen.classList.add('hidden');
  spoteoList.innerHTML = '';
  emptySpoteos.hidden = false;
  setGroupActionMode('join');
}

function renderSpoteos(spoteos) {
  spoteoList.innerHTML = '';
  if (!spoteos.length) {
    emptySpoteos.hidden = false;
    return;
  }

  emptySpoteos.hidden = true;

  spoteos.forEach((spoteo) => {
    const item = document.createElement('li');
    item.className = 'spoteo-card';
    item.innerHTML = `<strong>${spoteo.name}</strong>${spoteo.description ? `<p>${spoteo.description}</p>` : ''}`;
    spoteoList.appendChild(item);
  });
}

async function fetchHealth() {
  if (!healthButton) return;
  showStatus('Comprobando el backend…');
  try {
    const response = await fetch('/api/health');
    const data = await response.json();
    showStatus(`${data.message} (${data.status})`);
  } catch (error) {
    showStatus('No se pudo contactar con el backend. Revisa que esté arrancado.');
  }
}

async function createGroup(name) {
  if (!name) {
    showGroupCardAlert('Introduce un nombre para crear el grupo.');
    return;
  }

  clearGroupCardAlert();
  showStatus('Creando grupo…');
  try {
    const response = await fetch('/api/groups', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name }),
    });
    const data = await response.json();

    if (!response.ok) {
      showStatus(data.error || 'No se pudo crear el grupo.');
      showGroupCardAlert(data.error || 'No se pudo crear el grupo.');
      return;
    }

    setActiveGroup(data);
    showStatus('Grupo creado. ¡Listo para spoteos!');
    mobileGroupInput.value = '';
    mobileGroupModeTitle.classList.add('hidden');
    mobileGroupInput.placeholder = 'Código del grupo [ABC123]';
    clearGroupCardAlert();
  } catch (error) {
    showStatus('Error al crear el grupo. Intenta de nuevo.');
    showGroupCardAlert('Error al crear el grupo. Intenta de nuevo.');
  }
}

async function joinGroup(code) {
  if (!code) {
    showGroupCardAlert('Introduce un código de grupo.');
    return;
  }

  clearGroupCardAlert();
  showStatus('Buscando grupo…');
  try {
    const response = await fetch(`/api/groups/${code}`);
    const data = await response.json();

    if (!response.ok) {
      showStatus(data.error || 'No se encontró el grupo.');
      showGroupCardAlert('El código de grupo introducido no existe.');
      return;
    }

    setActiveGroup(data);
    showStatus('Grupo cargado. Ya puedes crear spoteos.');
    clearGroupCardAlert();
  } catch (error) {
    showStatus('Error al buscar el grupo. Intenta de nuevo.');
    showGroupCardAlert('Error al buscar el grupo. Intenta de nuevo.');
  }
}

let groupActionMode = 'join';

function setGroupActionMode(mode) {
  groupActionMode = mode;
  clearGroupCardAlert();

  if (mode === 'create') {
    mobileGroupModeTitle.classList.remove('hidden');
    mobileGroupInput.placeholder = 'Nombre del grupo';
    mobileGroupInput.value = '';
    joinButton.textContent = 'Unirse';
    toggleCreateButton.textContent = 'Crear grupo';
    return;
  }

  mobileGroupModeTitle.classList.add('hidden');
  mobileGroupInput.placeholder = 'Código del grupo [ABC123]';
  mobileGroupInput.value = '';
  joinButton.textContent = 'Unirse';
  toggleCreateButton.textContent = 'Crear grupo';
}

async function handleGroupAction(event) {
  event.preventDefault();
  const value = mobileGroupInput.value.trim();
  if (!value) return;

  if (groupActionMode === 'join') {
    await joinGroup(value.toUpperCase());
    return;
  }

  await createGroup(value);
}


async function addSpoteo(event) {
  event.preventDefault();
  const formData = new FormData(newSpoteoForm);
  const name = formData.get('name').trim();
  const description = formData.get('description').trim();
  const code = groupCodeNode.textContent;
  if (!name || !code) return;

  showStatus('Creando spoteo…');
  try {
    const response = await fetch(`/api/groups/${code}/spoteos`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, description }),
    });
    const data = await response.json();

    if (!response.ok) {
      showStatus(data.error || 'No se pudo crear el spoteo.');
      return;
    }

    const currentSpoteos = Array.from(spoteoList.children).map((node) => ({
      name: node.querySelector('strong')?.textContent || '',
      description: node.querySelector('p')?.textContent || '',
    }));
    currentSpoteos.unshift(data);
    renderSpoteos(currentSpoteos);
    newSpoteoForm.reset();
    showStatus('Spoteo creado. ¡Bien hecho!');
  } catch (error) {
    showStatus('Error al crear el spoteo. Intenta de nuevo.');
  }
}

document.addEventListener('DOMContentLoaded', () => {
  fetchHealth();
  setGroupActionMode('join');

  healthButton?.addEventListener('click', fetchHealth);
  mobileGroupForm?.addEventListener('submit', handleGroupAction);
  toggleCreateButton?.addEventListener('click', () => {
    if (groupActionMode === 'join') {
      setGroupActionMode('create');
      showStatus('Modo crear grupo activado.');
      return;
    }

    mobileGroupForm?.dispatchEvent(new Event('submit', { bubbles: true, cancelable: true }));
  });
  newSpoteoForm?.addEventListener('submit', addSpoteo);
  backButton?.addEventListener('click', clearGroupView);
});
