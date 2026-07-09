from flask import Flask, render_template, jsonify, request
import subprocess
import os
import sys
import threading
import time

# Thư mục dự án
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))

# Tạo app Flask với instance_path rõ ràng để tránh lỗi import trên một số phiên bản Python
app = Flask(__name__, template_folder='templates', instance_path=PROJECT_DIR)

# Biến lưu trạng thái
processes = {
    'sender': None,
    'receiver': None
}

@app.route('/')
def index():
    """Serve trang index.html"""
    return render_template('index.html')

@app.route('/api/status', methods=['GET'])
def get_status():
    """Lấy trạng thái các process"""
    return jsonify({
        'sender_running': processes['sender'] is not None and processes['sender'].poll() is None,
        'receiver_running': processes['receiver'] is not None and processes['receiver'].poll() is None
    })

@app.route('/api/start-sender', methods=['POST'])
def start_sender():
    """Chạy sender.py"""
    try:
        if processes['sender'] is not None and processes['sender'].poll() is None:
            return jsonify({'success': False, 'message': 'Sender đang chạy'}), 400

        sender_path = os.path.join(PROJECT_DIR, 'sender.py')
        processes['sender'] = subprocess.Popen(
            [sys.executable, sender_path],
            cwd=PROJECT_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        return jsonify({'success': True, 'message': 'Đã chạy Sender'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/start-receiver', methods=['POST'])
def start_receiver():
    """Chạy receiver.py"""
    try:
        if processes['receiver'] is not None and processes['receiver'].poll() is None:
            return jsonify({'success': False, 'message': 'Receiver đang chạy'}), 400

        receiver_path = os.path.join(PROJECT_DIR, 'receiver.py')
        processes['receiver'] = subprocess.Popen(
            [sys.executable, receiver_path],
            cwd=PROJECT_DIR,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE
        )
        
        return jsonify({'success': True, 'message': 'Đã chạy Receiver'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/stop-sender', methods=['POST'])
def stop_sender():
    """Dừng sender.py"""
    try:
        if processes['sender'] is not None:
            processes['sender'].terminate()
            processes['sender'].wait(timeout=5)
            processes['sender'] = None
        return jsonify({'success': True, 'message': 'Đã dừng Sender'})
    except Exception as e:
        if processes['sender'] is not None:
            processes['sender'].kill()
            processes['sender'] = None
        return jsonify({'success': True, 'message': 'Đã dừng Sender'})

@app.route('/api/stop-receiver', methods=['POST'])
def stop_receiver():
    """Dừng receiver.py"""
    try:
        if processes['receiver'] is not None:
            processes['receiver'].terminate()
            processes['receiver'].wait(timeout=5)
            processes['receiver'] = None
        return jsonify({'success': True, 'message': 'Đã dừng Receiver'})
    except Exception as e:
        if processes['receiver'] is not None:
            processes['receiver'].kill()
            processes['receiver'] = None
        return jsonify({'success': True, 'message': 'Đã dừng Receiver'})

if __name__ == '__main__':
    print("🚀 Server chạy tại http://localhost:5001 - server.py:102")
    print("📂 Thư mục: - server.py:103" + PROJECT_DIR)
    app.run(debug=False, port=5001, host='0.0.0.0')
