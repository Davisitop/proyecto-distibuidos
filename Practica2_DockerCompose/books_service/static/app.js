const apiUrl = '/books';
const bookList = document.getElementById('book-list');
const messageElement = document.getElementById('message');
const searchInput = document.getElementById('search-input');
const addBookForm = document.getElementById('add-book-form');

let books = [];

function showMessage(text, isError = false) {
  messageElement.textContent = text;
  messageElement.style.color = isError ? '#b91c1c' : '#047857';
}

async function fetchBooks() {
  try {
    const response = await fetch(apiUrl);
    books = await response.json();
    renderBookTable();
  } catch (error) {
    showMessage('Error al cargar los libros. Intenta de nuevo.', true);
  }
}

function filterBooks() {
  const query = searchInput.value.trim().toLowerCase();
  return books.filter((book) => {
    return (
      book.title.toLowerCase().includes(query) ||
      book.author.toLowerCase().includes(query)
    );
  });
}

function renderBookTable() {
  const visibleBooks = filterBooks();
  if (!visibleBooks.length) {
    bookList.innerHTML = '<p>No se encontraron libros para mostrar.</p>';
    return;
  }

  const rows = visibleBooks.map((book) => {
    return `
      <tr>
        <td>${book.id}</td>
        <td>${escapeHtml(book.title)}</td>
        <td>${escapeHtml(book.author)}</td>
        <td>
          <button class="small-button" type="button" data-action="edit" data-id="${book.id}">Editar</button>
          <button class="small-button delete" type="button" data-action="delete" data-id="${book.id}">Eliminar</button>
        </td>
      </tr>
    `;
  }).join('');

  bookList.innerHTML = `
    <table class="table" aria-label="Lista de libros">
      <thead>
        <tr>
          <th>ID</th>
          <th>Título</th>
          <th>Autor</th>
          <th>Acciones</th>
        </tr>
      </thead>
      <tbody>${rows}</tbody>
    </table>
  `;
}

function escapeHtml(value) {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
}

async function createBook(event) {
  event.preventDefault();
  const title = document.getElementById('title-input').value.trim();
  const author = document.getElementById('author-input').value.trim();

  if (!title || !author) {
    showMessage('Debes ingresar título y autor.', true);
    return;
  }

  try {
    const response = await fetch(apiUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, author }),
    });

    const result = await response.json();
    if (!response.ok) {
      showMessage(result.error || 'No se pudo crear el libro.', true);
      return;
    }

    showMessage('Libro añadido correctamente.');
    addBookForm.reset();
    await fetchBooks();
  } catch (error) {
    showMessage('Error al añadir libro. Intenta de nuevo.', true);
  }
}

async function removeBook(bookId) {
  try {
    const response = await fetch(apiUrl, {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({ action: 'delete', id: bookId }),
    });
    const result = await response.json();
    if (!response.ok) {
      showMessage(result.error || 'No se pudo eliminar el libro.', true);
      return;
    }
    showMessage('Libro eliminado correctamente.');
    await fetchBooks();
  } catch (error) {
    showMessage('Error al eliminar libro. Intenta de nuevo.', true);
  }
}

async function editBook(bookId) {
  const book = books.find((bookItem) => bookItem.id === Number(bookId));
  if (!book) {
    showMessage('Libro no encontrado.', true);
    return;
  }

  const newTitle = prompt('Nuevo título:', book.title);
  if (newTitle === null) return;

  const newAuthor = prompt('Nuevo autor:', book.author);
  if (newAuthor === null) return;

  try {
    const response = await fetch(apiUrl, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id: book.id, title: newTitle.trim(), author: newAuthor.trim() }),
    });
    const result = await response.json();
    if (!response.ok) {
      showMessage(result.error || 'No se pudo actualizar el libro.', true);
      return;
    }
    showMessage('Libro actualizado correctamente.');
    await fetchBooks();
  } catch (error) {
    showMessage('Error al actualizar libro. Intenta de nuevo.', true);
  }
}

bookList.addEventListener('click', async (event) => {
  const button = event.target.closest('button');
  if (!button) return;

  const action = button.dataset.action;
  const bookId = button.dataset.id;

  if (action === 'delete') {
    if (confirm('¿Estás seguro de que deseas eliminar este libro?')) {
      await removeBook(bookId);
    }
  } else if (action === 'edit') {
    await editBook(bookId);
  }
});

searchInput.addEventListener('input', renderBookTable);
addBookForm.addEventListener('submit', createBook);

fetchBooks();
