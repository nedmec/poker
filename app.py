from flask import Flask, render_template, request
from flask_socketio import SocketIO, join_room, leave_room, emit
import random
import json
from poker_core import PokerGame, Card

app = Flask(__name__)
app.config['SECRET_KEY'] = 'poker_game_secret_key'
socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

# 游戏房间存储
rooms = {}

# 玩家存储
players = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/room/<room_id>')
def room(room_id):
    return render_template('game.html', room_id=room_id)

@socketio.on('create_room')
def handle_create_room(data):
    nickname = data['nickname']
    room_id = str(random.randint(1000, 9999))
    
    rooms[room_id] = {
        'id': room_id,
        'creator': nickname,
        'players': [],
        'status': 'waiting',  # waiting, playing, finished
        'game': None
    }
    
    emit('room_created', {'room_id': room_id, 'message': '房间创建成功！'})

@socketio.on('join_room')
def handle_join_room(data):
    room_id = data['room_id']
    nickname = data['nickname']
    
    if room_id not in rooms:
        emit('error', {'message': '房间不存在！'})
        return
    
    room = rooms[room_id]
    if len(room['players']) >= 8:
        emit('error', {'message': '房间已满！'})
        return
    
    # 检查昵称是否已存在
    if any(player['nickname'] == nickname for player in room['players']):
        emit('error', {'message': '昵称已存在！'})
        return
    
    # 创建玩家对象
    player = {
        'id': request.sid,
        'nickname': nickname,
        'chips': 1000,
        'status': 'active',  # active, folded, all_in
        'cards': [],
        'bet': 0
    }
    
    # 加入房间
    join_room(room_id)
    room['players'].append(player)
    players[request.sid] = player
    
    # 发送更新
    emit('room_updated', {
        'room': room,
        'message': f'{nickname} 加入了房间！'
    }, room=room_id)
    
    emit('joined_room', {'room_id': room_id, 'player': player})

@socketio.on('reconnect_room')
def handle_reconnect_room(data):
    room_id = data['room_id']
    nickname = data['nickname']
    
    if room_id not in rooms:
        emit('error', {'message': '房间不存在！'})
        return
    
    room = rooms[room_id]
    
    # 查找是否有相同昵称的玩家已存在（可能是刷新页面导致的断开重连）
    existing_player = next((p for p in room['players'] if p['nickname'] == nickname), None)
    
    if existing_player:
        # 更新玩家的socket id
        join_room(room_id)
        players[request.sid] = existing_player
        existing_player['id'] = request.sid
        
        # 发送更新
        emit('room_updated', {
            'room': room,
            'message': f'{nickname} 重新连接了！'
        }, room=room_id)
        
        emit('joined_room', {'room_id': room_id, 'player': existing_player})
    else:
        # 新玩家加入
        handle_join_room(data)

@socketio.on('leave_room')
def handle_leave_room(data):
    room_id = data['room_id']
    player_sid = request.sid
    
    if room_id in rooms:
        room = rooms[room_id]
        player = next((p for p in room['players'] if p['id'] == player_sid), None)
        
        if player:
            room['players'].remove(player)
            leave_room(room_id)
            del players[player_sid]
            
            emit('room_updated', {
                'room': room,
                'message': f'{player["nickname"]} 离开了房间！'
            }, room=room_id)

@socketio.on('get_rooms')
def handle_get_rooms():
    waiting_rooms = [room for room in rooms.values() if room['status'] == 'waiting']
    emit('rooms_list', {'rooms': waiting_rooms})

@socketio.on('disconnect')
def handle_disconnect():
    player_sid = request.sid
    if player_sid in players:
        # 查找玩家所在的房间
        for room_id, room in rooms.items():
            player = next((p for p in room['players'] if p['id'] == player_sid), None)
            if player:
                room['players'].remove(player)
                leave_room(room_id)
                del players[player_sid]
                
                # 创建一个不包含poker_game属性的房间副本，避免JSON序列化错误
                room_copy = {
                    'id': room['id'],
                    'creator': room['creator'],
                    'players': room['players'],
                    'status': room['status'],
                    'game': room.get('game', None)
                }
                
                emit('room_updated', {
                    'room': room_copy,
                    'message': f'{player["nickname"]} 断开了连接！'
                }, room=room_id)
                break

@socketio.on('start_game')
def handle_start_game(data):
    room_id = data['room_id']
    
    if room_id not in rooms:
        emit('error', {'message': '房间不存在！'})
        return
    
    room = rooms[room_id]
    
    if len(room['players']) < 2:
        emit('error', {'message': '至少需要2名玩家才能开始游戏！'})
        return
    
    room['status'] = 'playing'
    
    # 创建游戏实例
    poker_game = PokerGame(room['players'])
    room['poker_game'] = poker_game
    
    # 开始游戏
    game_state = poker_game.start_game()
    
    # 更新房间游戏状态
    room['game'] = {
        'round': game_state['current_round'],
        'pot': game_state['pot'],
        'community_cards': [{'rank': card.rank, 'suit': card.suit} for card in game_state['community_cards']],
        'current_player_index': game_state['current_player_index'],
        'last_bet': game_state['last_bet'],
        'small_blind': poker_game.small_blind,
        'big_blind': poker_game.big_blind
    }
    
    # 创建一个用于发送给前端的房间副本，避免修改原始玩家对象
    room_copy = {
        'id': room['id'],
        'creator': room['creator'],
        'players': [],
        'status': room['status'],
        'game': room['game']
    }
    
    # 将玩家的cards属性从Card对象转换为字典，而不修改原始玩家对象
    for player in room['players']:
        player_copy = player.copy()
        player_copy['cards'] = [{'rank': card.rank, 'suit': card.suit} for card in player['cards']]
        room_copy['players'].append(player_copy)
    
    emit('game_started', {'room': room_copy}, room=room_id)

@socketio.on('game_action')
def handle_game_action(data):
    room_id = data['room_id']
    action = data['action']
    amount = data.get('amount', 0)
    
    if room_id not in rooms:
        emit('error', {'message': '房间不存在！'})
        return
    
    room = rooms[room_id]
    if not room.get('poker_game'):
        emit('error', {'message': '游戏未开始！'})
        return
    
    poker_game = room['poker_game']
    current_player = room['players'][poker_game.current_player_index]
    
    # 检查是否是当前玩家的回合
    if current_player['id'] != request.sid:
        emit('error', {'message': '不是你的回合！'})
        return
    
    message = ''
    
    # 处理游戏操作
    if action == 'fold':
        poker_game.fold(current_player)
        message = f'{current_player["nickname"]} 弃牌了！'
    elif action == 'check':
        if not poker_game.check(current_player):
            emit('error', {'message': '无法看牌！'})
            return
        message = f'{current_player["nickname"]} 看牌了！'
    elif action == 'call':
        if not poker_game.call(current_player):
            emit('error', {'message': '无法跟注！'})
            return
        message = f'{current_player["nickname"]} 跟注了！'
    elif action == 'raise':
        if amount <= 0:
            emit('error', {'message': '加注金额必须大于0！'})
            return
        if not poker_game.raise_bet(current_player, amount):
            emit('error', {'message': '无法加注！'})
            return
        message = f'{current_player["nickname"]} 加注了 {amount} 筹码！'
    elif action == 'all_in':
        if not poker_game.all_in(current_player):
            emit('error', {'message': '无法全押！'})
            return
        message = f'{current_player["nickname"]} 全押了！'
    else:
        emit('error', {'message': '无效的操作！'})
        return
    
    # 切换到下一个玩家
    poker_game.next_player()
    
    # 更新房间游戏状态
    room['game'] = {
        'round': poker_game.current_round,
        'pot': poker_game.pot,
        'community_cards': [{'rank': card.rank, 'suit': card.suit} for card in poker_game.community_cards],
        'current_player_index': poker_game.current_player_index,
        'last_bet': poker_game.last_bet,
        'small_blind': poker_game.small_blind,
        'big_blind': poker_game.big_blind
    }
    
    # 检查是否需要进入下一回合或结束游戏
    active_players = [p for p in room['players'] if p['status'] == 'active']
    
    # 创建用于发送给前端的房间副本
    room_copy = {
        'id': room['id'],
        'creator': room['creator'],
        'players': [],
        'status': room['status'],
        'game': room['game']
    }
    
    # 将玩家的cards属性从Card对象转换为字典
    for player in room['players']:
        player_copy = player.copy()
        player_copy['cards'] = [{'rank': card.rank, 'suit': card.suit} for card in player['cards']]
        room_copy['players'].append(player_copy)
    
    if len(active_players) <= 1:
        # 只有一个活跃玩家，游戏结束
        winner = active_players[0] if active_players else None
        if winner:
            winner['chips'] += poker_game.pot
            message += f' 游戏结束，{winner["nickname"]} 获胜！'
        
        # 更新房间副本中的玩家筹码
        for player_copy in room_copy['players']:
            original_player = next(p for p in room['players'] if p['id'] == player_copy['id'])
            player_copy['chips'] = original_player['chips']
        
        # 准备玩家手牌信息，包含牌力名称
        player_hands_info = []
        if winner:
            # 评估获胜者的手牌
            winner_hand = poker_game.evaluate_hand(winner['cards'] + poker_game.community_cards)
            winner_hand_name = poker_game.get_hand_name(winner_hand)
            winner_copy = next(p for p in room_copy['players'] if p['id'] == winner['id'])
            player_hands_info.append({
                'player': winner_copy,
                'hand_name': winner_hand_name
            })
        
        emit('game_over', {
            'room': room_copy,
            'winners': [room_copy['players'][room['players'].index(winner)]] if winner else [],
            'pot': poker_game.pot,
            'message': message,
            'best_hand_name': player_hands_info[0]['hand_name'] if player_hands_info else '',
            'player_hands_info': player_hands_info
        }, room=room_id)
        
        # 重置游戏状态
        room['status'] = 'waiting'
        room.pop('poker_game', None)
    else:
        # 检查是否所有活跃玩家都已下注相同金额
        all_active_players = [p for p in room['players'] if p['status'] == 'active']
        all_bets_equal = True
        
        # 检查所有活跃玩家的下注是否相等
        if len(all_active_players) > 0:
            reference_bet = all_active_players[0]['bet']
            for player in all_active_players[1:]:
                if player['bet'] != reference_bet:
                    all_bets_equal = False
                    break
        
        # 检查是否完成了一整个下注轮（回到了初始玩家）
        poker_game = room['poker_game']
        completed_round = poker_game.current_player_index == poker_game.initial_current_player_index
        
        # 进入下一回合
        if all_bets_equal and completed_round:
            # 进入下一回合
            next_round_result = poker_game.next_round()
            
            if isinstance(next_round_result, dict) and 'winners' in next_round_result:
                # 游戏结束，摊牌结果
                winners = next_round_result['winners']
                message += f' 游戏结束！'
                
                # 更新房间游戏状态
                room['game']['community_cards'] = [{'rank': card.rank, 'suit': card.suit} for card in poker_game.community_cards]
                room['game']['round'] = poker_game.current_round
                
                # 更新房间副本
                room_copy['game'] = room['game']
                
                # 更新房间副本中的玩家筹码
                for player_copy in room_copy['players']:
                    original_player = next(p for p in room['players'] if p['id'] == player_copy['id'])
                    player_copy['chips'] = original_player['chips']
                
                # 转换获胜者列表为房间副本中的玩家对象
                winners_copy = []
                for winner in winners:
                    winner_copy = next(p for p in room_copy['players'] if p['id'] == winner['id'])
                    winners_copy.append(winner_copy)
                
                # 准备玩家手牌信息，包含牌力名称
                player_hands_info = []
                for player, hand, hand_name in next_round_result['player_hands']:
                    player_copy = next(p for p in room_copy['players'] if p['id'] == player['id'])
                    player_hands_info.append({
                        'player': player_copy,
                        'hand_name': hand_name
                    })
                
                emit('game_over', {
                    'room': room_copy,
                    'winners': winners_copy,
                    'pot': next_round_result['pot'],
                    'message': message,
                    'best_hand_name': next_round_result['best_hand_name'],
                    'player_hands_info': player_hands_info
                }, room=room_id)
                
                # 重置游戏状态
                room['status'] = 'waiting'
                room.pop('poker_game', None)
            else:
                # 更新回合信息
                room['game']['round'] = next_round_result['current_round']
                room['game']['community_cards'] = [{'rank': card.rank, 'suit': card.suit} for card in next_round_result['community_cards']]
                room['game']['current_player_index'] = next_round_result['current_player_index']
                room['game']['last_bet'] = 0
                
                # 更新房间副本
                room_copy['game'] = room['game']
                
                message += f' 进入{next_round_result["current_round"]}回合！'
        
        emit('game_updated', {
            'room': room_copy,
            'message': message
        }, room=room_id)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=5001, debug=True)