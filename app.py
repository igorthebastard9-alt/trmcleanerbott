from flask import Flask, render_template, request
import os
from regenerator import process_image
from api_wrapper import api_bp

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'input'
app.config['OUTPUT_FOLDER'] = 'output'
app.config['STATIC_FOLDER'] = 'static'


# Ensure directories exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

app.register_blueprint(api_bp)

@app.route('/', methods=['GET'])
def index():

    return render_template('index.html', message=None, processed=False)

@app.route('/upload', methods=['POST'])
def upload_files():
    files = []
    for i in range(1, 5):  # Check for up to 4 files (file1 to file4)
        file_key = f'file{i}'
        if file_key in request.files and request.files[file_key].filename != '':
            files.append(request.files[file_key])

    if not files:
        return render_template('index.html', message="No files uploaded. Please select at least one image.", processed=False)

    # Clear input folder before saving new files
    for old_file in os.listdir(app.config['UPLOAD_FOLDER']):
        os.remove(os.path.join(app.config['UPLOAD_FOLDER'], old_file))

    # Save uploaded files and process them
    for file in files:
        input_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(input_path)
        process_image(input_path, app.config['OUTPUT_FOLDER'])

    return render_template('index.html', message=f"Successfully processed {len(files)} image(s).", processed=True)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')