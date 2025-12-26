import random
from collections import Counter

# 卡牌定义
SUITS = ['♠', '♥', '♦', '♣']
RANKS = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']

class Card:
    def __init__(self, suit, rank):
        self.suit = suit
        self.rank = rank
        self.value = RANKS.index(rank)
    
    def __str__(self):
        return f"{self.rank}{self.suit}"
    
    def __repr__(self):
        return self.__str__()

class Deck:
    def __init__(self):
        self.cards = [Card(suit, rank) for suit in SUITS for rank in RANKS]
        self.shuffle()
    
    def shuffle(self):
        random.shuffle(self.cards)
    
    def deal(self, num):
        return [self.cards.pop() for _ in range(num)] if len(self.cards) >= num else []

class PokerGame:
    def __init__(self, players):
        self.players = players
        self.deck = Deck()
        self.community_cards = []
        self.pot = 0
        self.current_round = 'preflop'
        self.current_player_index = 0
        self.small_blind = 5
        self.big_blind = 10
        self.last_bet = 0
        self.round_bet = 0
        self.dealer_index = 0
        self.game_state = 'waiting'
    
    def start_game(self):
        self.game_state = 'playing'
        self.deck = Deck()
        self.community_cards = []
        self.pot = 0
        self.current_round = 'preflop'
        self.current_player_index = (self.dealer_index + 1) % len(self.players)
        self.last_bet = 0
        self.round_bet = 0
        
        # 重置玩家状态
        for player in self.players:
            player['status'] = 'active'
            player['cards'] = []
            player['bet'] = 0
        
        # 发底牌
        for _ in range(2):
            for player in self.players:
                player['cards'].append(self.deck.deal(1)[0])
        
        # 计算盲注
        small_blind_player = self.players[(self.dealer_index + 1) % len(self.players)]
        big_blind_player = self.players[(self.dealer_index + 2) % len(self.players)]
        
        # 小盲注
        self.place_bet(small_blind_player, self.small_blind)
        # 大盲注
        self.place_bet(big_blind_player, self.big_blind)
        
        self.current_player_index = (self.dealer_index + 3) % len(self.players)
        self.last_bet = self.big_blind
        
        return {
            'community_cards': self.community_cards,
            'pot': self.pot,
            'current_round': self.current_round,
            'current_player_index': self.current_player_index,
            'last_bet': self.last_bet,
            'players': self.players
        }
    
    def place_bet(self, player, amount):
        if player['chips'] >= amount:
            player['chips'] -= amount
            player['bet'] += amount
            self.pot += amount
            return True
        return False
    
    def call(self, player):
        amount_to_call = self.last_bet - player['bet']
        if amount_to_call == 0:
            return self.check(player)
        else:
            return self.place_bet(player, amount_to_call)
    
    def check(self, player):
        if self.last_bet == player['bet']:
            return True
        return False
    
    def raise_bet(self, player, amount):
        amount_to_call = self.last_bet - player['bet']
        total_bet = amount_to_call + amount
        
        if self.place_bet(player, total_bet):
            self.last_bet = player['bet']
            return True
        return False
    
    def all_in(self, player):
        return self.place_bet(player, player['chips'])
    
    def fold(self, player):
        player['status'] = 'folded'
        return True
    
    def __init__(self, players):
        self.players = players
        self.deck = Deck()
        self.community_cards = []
        self.pot = 0
        self.current_round = 'preflop'
        self.current_player_index = 0
        self.small_blind = 5
        self.big_blind = 10
        self.last_bet = 0
        self.round_bet = 0
        self.dealer_index = 0
        self.game_state = 'waiting'
        self.initial_current_player_index = 0  # 记录当前回合开始时的玩家索引
    
    def start_game(self):
        self.game_state = 'playing'
        self.deck = Deck()
        self.community_cards = []
        self.pot = 0
        self.current_round = 'preflop'
        self.current_player_index = (self.dealer_index + 1) % len(self.players)
        self.initial_current_player_index = self.current_player_index  # 记录初始玩家索引
        self.last_bet = 0
        self.round_bet = 0
        
        # 重置玩家状态
        for player in self.players:
            player['status'] = 'active'
            player['cards'] = []
            player['bet'] = 0
        
        # 发底牌
        for _ in range(2):
            for player in self.players:
                player['cards'].append(self.deck.deal(1)[0])
        
        # 计算盲注
        small_blind_player = self.players[(self.dealer_index + 1) % len(self.players)]
        big_blind_player = self.players[(self.dealer_index + 2) % len(self.players)]
        
        # 小盲注
        self.place_bet(small_blind_player, self.small_blind)
        # 大盲注
        self.place_bet(big_blind_player, self.big_blind)
        
        self.current_player_index = (self.dealer_index + 3) % len(self.players)
        self.initial_current_player_index = self.current_player_index  # 更新初始玩家索引
        self.last_bet = self.big_blind
        
        return {
            'community_cards': self.community_cards,
            'pot': self.pot,
            'current_round': self.current_round,
            'current_player_index': self.current_player_index,
            'last_bet': self.last_bet,
            'players': self.players
        }
    
    def next_player(self):
        # 找到下一个活跃玩家
        original_index = self.current_player_index
        while True:
            self.current_player_index = (self.current_player_index + 1) % len(self.players)
            if self.players[self.current_player_index]['status'] == 'active':
                break
            # 防止无限循环
            if self.current_player_index == original_index:
                break
    
    def next_round(self):
        # 重置所有玩家的本轮下注
        for player in self.players:
            player['bet'] = 0
        
        self.last_bet = 0
        self.current_player_index = self.dealer_index
        self.initial_current_player_index = self.current_player_index  # 记录新回合的初始玩家索引
        
        if self.current_round == 'preflop':
            # 翻牌 - 发出3张公共牌
            self.community_cards.extend(self.deck.deal(3))
            self.current_round = 'flop'
        elif self.current_round == 'flop':
            # 转牌 - 发出第4张公共牌
            self.community_cards.append(self.deck.deal(1)[0])
            self.current_round = 'turn'
        elif self.current_round == 'turn':
            # 河牌 - 发出第5张公共牌后直接进入摊牌
            self.community_cards.append(self.deck.deal(1)[0])
            # 河牌发出后直接进入摊牌，不进行加注
            self.current_round = 'showdown'
            return self.determine_winner()
        elif self.current_round == 'river':
            # 摊牌
            self.current_round = 'showdown'
            return self.determine_winner()
        
        # 找到第一个活跃玩家
        while self.players[self.current_player_index]['status'] != 'active':
            self.current_player_index = (self.current_player_index + 1) % len(self.players)
        
        self.initial_current_player_index = self.current_player_index  # 更新初始玩家索引
        
        return {
            'community_cards': self.community_cards,
            'current_round': self.current_round,
            'current_player_index': self.current_player_index
        }
    
    def determine_winner(self):
        # 获取所有未弃牌的玩家
        active_players = [player for player in self.players if player['status'] != 'folded']
        
        if not active_players:
            return None
        
        # 评估每个玩家的手牌
        player_hands = []
        for player in active_players:
            hand = self.evaluate_hand(player['cards'] + self.community_cards)
            hand_name = self.get_hand_name(hand)
            player_hands.append((player, hand, hand_name))
        
        # 按手牌大小排序
        player_hands.sort(key=lambda x: x[1], reverse=True)
        
        # 确定赢家
        winners = [player_hands[0][0]]
        best_hand = player_hands[0][1]
        best_hand_name = player_hands[0][2]
        
        for i in range(1, len(player_hands)):
            if player_hands[i][1] == best_hand:
                winners.append(player_hands[i][0])
            else:
                break
        
        # 分配奖金
        prize_per_winner = self.pot // len(winners)
        for winner in winners:
            winner['chips'] += prize_per_winner
        
        # 处理余数
        remainder = self.pot % len(winners)
        for i in range(remainder):
            winners[i]['chips'] += 1
        
        # 更新庄家位置
        self.dealer_index = (self.dealer_index + 1) % len(self.players)
        
        return {
            'winners': winners,
            'best_hand': best_hand,
            'best_hand_name': best_hand_name,
            'player_hands': player_hands,
            'pot': self.pot
        }
    
    def evaluate_hand(self, cards):
        # 确保有7张牌
        if len(cards) < 7:
            return (0,)
        
        # 生成所有可能的5张牌组合
        from itertools import combinations
        all_combinations = list(combinations(cards, 5))
        
        # 评估每个组合
        best_hand = (0,)
        for combo in all_combinations:
            hand_rank = self.rank_hand(combo)
            if hand_rank > best_hand:
                best_hand = hand_rank
        
        return best_hand
    
    def rank_hand(self, cards):
        # 按牌值排序
        ranked_cards = sorted(cards, key=lambda x: x.value, reverse=True)
        ranks = [card.value for card in ranked_cards]
        suits = [card.suit for card in ranked_cards]
        
        # 检查同花
        is_flush = len(set(suits)) == 1
        
        # 检查顺子
        is_straight = self.is_straight(ranks)
        
        # 计算牌值计数
        rank_counts = Counter(ranks)
        counts = sorted(rank_counts.values(), reverse=True)
        
        # 皇家同花顺
        if is_straight and is_flush and ranks[0] == 12:  # A
            return (10, ranks)
        
        # 同花顺
        if is_straight and is_flush:
            return (9, ranks)
        
        # 四条
        if counts == [4, 1]:
            four_of_a_kind = [r for r, c in rank_counts.items() if c == 4][0]
            kicker = [r for r, c in rank_counts.items() if c == 1][0]
            return (8, four_of_a_kind, kicker)
        
        # 葫芦
        if counts == [3, 2]:
            three_of_a_kind = [r for r, c in rank_counts.items() if c == 3][0]
            pair = [r for r, c in rank_counts.items() if c == 2][0]
            return (7, three_of_a_kind, pair)
        
        # 同花
        if is_flush:
            return (6, ranks)
        
        # 顺子
        if is_straight:
            return (5, ranks)
        
        # 三条
        if counts == [3, 1, 1]:
            three_of_a_kind = [r for r, c in rank_counts.items() if c == 3][0]
            kickers = sorted([r for r, c in rank_counts.items() if c == 1], reverse=True)
            return (4, three_of_a_kind, kickers)
        
        # 两对
        if counts == [2, 2, 1]:
            pairs = sorted([r for r, c in rank_counts.items() if c == 2], reverse=True)
            kicker = [r for r, c in rank_counts.items() if c == 1][0]
            return (3, pairs[0], pairs[1], kicker)
        
        # 一对
        if counts == [2, 1, 1, 1]:
            pair = [r for r, c in rank_counts.items() if c == 2][0]
            kickers = sorted([r for r, c in rank_counts.items() if c == 1], reverse=True)
            return (2, pair, kickers)
        
        # 高牌
        return (1, ranks)
    
    def is_straight(self, ranks):
        # 去重并排序
        unique_ranks = sorted(list(set(ranks)), reverse=True)
        
        # 检查是否有5个连续的牌值
        for i in range(len(unique_ranks) - 4):
            if unique_ranks[i] - unique_ranks[i + 4] == 4:
                return True
        
        # 检查A-2-3-4-5的特殊情况
        if 12 in unique_ranks and 0 in unique_ranks and 1 in unique_ranks and 2 in unique_ranks and 3 in unique_ranks:
            return True
        
        return False
    
    def get_hand_name(self, hand_rank):
        hand_names = {
            10: '皇家同花顺',
            9: '同花顺',
            8: '四条',
            7: '葫芦',
            6: '同花',
            5: '顺子',
            4: '三条',
            3: '两对',
            2: '一对',
            1: '高牌'
        }
        return hand_names.get(hand_rank[0], '未知牌型')