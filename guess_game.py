from flask import Flask, render_template, request, session, redirect, url_for
import random

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # 请替换为实际的密钥

@app.route('/', methods=['GET', 'POST'])
def index():
    # 初始化游戏
    if 'target' not in session:
        session['target'] = ''.join(random.sample('0123456789', 4))
        session['attempts'] = 0
        session['history'] = []
        session['scores'] = session.get('scores', {})
    
    message = ''
    
    if request.method == 'POST':
        guess = request.form.get('guess', '')
        
        # 验证输入
        if len(guess) != 4 or not guess.isdigit() or len(set(guess)) != 4:
            message = "请输入4位不重复的数字！"
        else:
            session['attempts'] += 1
            target = session['target']
            
            # 计算正确数字和正确位置
            correct_digits = len(set(guess) & set(target))
            correct_positions = sum(g == t for g, t in zip(guess, target))
            
            # 保存猜测历史
            session['history'].append({
                'guess': guess,
                'correct_digits': correct_digits,
                'correct_positions': correct_positions
            })
            
            # 检查是否猜中
            if guess == target:
                # 记录分数
                session['scores'][target] = session['attempts']
                message = f"恭喜！你猜对了数字 {target}，用了 {session['attempts']} 次尝试。"
                
                # 重置游戏
                session.pop('target', None)
                session.pop('attempts', None)
                session.pop('history', None)
                return render_template('index.html', message=message, scores=session['scores'])
    
    return render_template('index.html', 
                          message=message, 
                          history=session.get('history', []),
                          scores=session.get('scores', {}))

@app.route('/newgame')
def new_game():
    # 开始新游戏
    session.pop('target', None)
    session.pop('attempts', None)
    session.pop('history', None)
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=12345, debug=True)