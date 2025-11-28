import sys
import os
import markdown
from flask import Flask, render_template, jsonify, request

# Пути
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CONTENT_DIR = os.path.join(BASE_DIR, 'content')

app = Flask(__name__)

def get_logs_list():
    logs = []
    if not os.path.exists(CONTENT_DIR):
        os.makedirs(CONTENT_DIR)
        
    for filename in sorted(os.listdir(CONTENT_DIR)):
        if filename.endswith(".md"):
            filepath = os.path.join(CONTENT_DIR, filename)
            title = filename
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    first_line = f.readline()
                    if first_line.startswith('#'):
                        title = first_line.replace('#', '').strip()
            except:
                pass
            logs.append({'id': filename, 'title': title})
    return logs

@app.route('/')
def index():
    return render_template('dashboard.html', logs=get_logs_list(), current_log=None)

@app.route('/log/<filename>')
def view_log(filename):
    filepath = os.path.join(CONTENT_DIR, filename)
    if not os.path.exists(filepath):
        return "Log not found", 404

    with open(filepath, 'r', encoding='utf-8') as f:
        raw_content = f.read()
    
    # Рендерим MD без особых расширений, парсинг задач возьмем на себя в JS
    html_content = markdown.markdown(raw_content, extensions=['fenced_code', 'tables'])
    
    return render_template('dashboard.html', 
                           logs=get_logs_list(), 
                           current_log={
                               'id': filename, 
                               'html': html_content
                           })

@app.route('/api/append_log', methods=['POST'])
def append_log():
    data = request.json
    filename = data.get('filename')
    text = data.get('text')
    
    if not filename or not text: return jsonify({'error': 'No data'}), 400
    filepath = os.path.join(CONTENT_DIR, filename)
    
    try:
        with open(filepath, 'a', encoding='utf-8') as f:
            if text.strip().startswith('##'):
                f.write(f"\n\n{text}")
            else:
                f.write(f"\n\n* {text}")
        return jsonify({'status': 'ok'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/toggle_task', methods=['POST'])
def toggle_task():
    """
    Переключает состояние задачи [ ] <-> [x] в файле.
    Ищет строку, содержащую переданный текст задачи.
    """
    data = request.json
    filename = data.get('filename')
    task_text = data.get('text') # Текст задачи без [ ] или [x]
    is_checked = data.get('checked') # Желаемое состояние

    if not filename or not task_text:
        return jsonify({'error': 'No data'}), 400

    filepath = os.path.join(CONTENT_DIR, filename)
    if not os.path.exists(filepath):
        return jsonify({'error': 'File not found'}), 404

    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        new_lines = []
        found = False
        
        # Очищаем текст задачи от лишних пробелов для поиска
        clean_search = task_text.strip()

        for line in lines:
            # Если строка содержит наш текст и маркер задачи
            if clean_search in line and ('[ ]' in line or '[x]' in line or '[X]' in line):
                if is_checked:
                    new_line = line.replace('[ ]', '[x]')
                else:
                    new_line = line.replace('[x]', '[ ]').replace('[X]', '[ ]')
                new_lines.append(new_line)
                found = True
            else:
                new_lines.append(line)

        if found:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.writelines(new_lines)
            return jsonify({'status': 'ok'})
        else:
            return jsonify({'error': 'Task not found in file'}), 404

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)