from flask import Flask,render_template,redirect,request,url_for,flash
import sqlite3

app = Flask(__name__)
app.secret_key = "super secret key"
DB = "notes.db"


def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_db()
    conn.execute('''    
        CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT, 
        title TEXT,
        content TEXT
        )
    ''')
    conn.commit()
    conn.close()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/notes')
def notes_list():
    conn = get_db()
    notes = conn.execute(''' SELECT * FROM notes ORDER BY id DESC''').fetchall()
    conn.close()
    return render_template('notes_list.html', notes=notes)


@app.route('/notes/<int:id>')
def note_detail(id):
    conn = get_db()
    note = conn.execute(''' SELECT * FROM notes where id = ?''',(id,)).fetchone()
    conn.close()
    if note is None:
        return "Заметка не найдена", 404
    return render_template("note_detail.html", note=note)


@app.route('/notes/new', methods=['GET', 'POST'])
def note_new():

    if request.method == 'POST':
        title = request.form.get('title','')
        content = request.form.get('content', '')

        if not title or not content:
            flash('Заполните название и содержание')
            return redirect(url_for('note_new'))

        conn = get_db()
        note = conn.execute('''
            INSERT INTO notes (title, content)
            VALUES (?, ?)
        ''',(title, content))
        conn.commit()
        conn.close()

        flash('Заметка добавлена')
        return redirect(url_for('notes_list'))

    return render_template('note_form.html')


@app.route('/notes/<int:id>/edit', methods = ['GET', 'POST'])
def note_edit(id):
    conn = get_db()
    note = conn.execute('SELECT * FROM notes WHERE id = ?', (id,)).fetchone()
    conn.close()

    if note is None:
        return "Заметка не найдена", 404

    if request.method == 'POST':
        title = request.form.get('title','')
        content = request.form.get('content','')

        if not title or not content:
            flash('Заполните название и содержание')
            return redirect(url_for('note_edit', id=id))

        conn = get_db()
        conn.execute(''' UPDATE notes SET title = ?, content = ? WHERE id = ?''',( title,content,id))
        conn.commit()
        conn.close()

        flash('Заметка обновлена')
        return redirect(url_for('note_detail', id=id))

    return render_template('note_form.html', note=note)


@app.route('/notes/<int:id>/delete',methods=['POST'])
def note_delete(id):
    conn = get_db()
    conn.execute('DELETE FROM notes WHERE id = ?',(id,))
    conn.commit()
    conn.close()

    flash('Заметка удалена')
    return redirect(url_for('notes_list'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)





