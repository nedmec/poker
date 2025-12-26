import pytest
from poker_core import Card, Deck, PokerGame

class TestCard:
    def test_card_creation(self):
        card = Card('♠', 'A')
        assert card.suit == '♠'
        assert card.rank == 'A'
        assert card.value == 12
    
    def test_card_string(self):
        card = Card('♥', 'K')
        assert str(card) == 'K♥'

class TestDeck:
    def test_deck_creation(self):
        deck = Deck()
        assert len(deck.cards) == 52
    
    def test_deck_shuffle(self):
        deck1 = Deck()
        deck2 = Deck()
        cards1 = [str(card) for card in deck1.cards]
        cards2 = [str(card) for card in deck2.cards]
        assert cards1 != cards2
    
    def test_deck_deal(self):
        deck = Deck()
        cards = deck.deal(5)
        assert len(cards) == 5
        assert len(deck.cards) == 47

class TestPokerGame:
    def test_game_initialization(self):
        players = [
            {'id': '1', 'nickname': 'Player1', 'chips': 1000, 'status': 'active', 'cards': [], 'bet': 0},
            {'id': '2', 'nickname': 'Player2', 'chips': 1000, 'status': 'active', 'cards': [], 'bet': 0}
        ]
        game = PokerGame(players)
        assert game.players == players
        assert game.game_state == 'waiting'
        assert game.small_blind == 5
        assert game.big_blind == 10
    
    def test_start_game(self):
        players = [
            {'id': '1', 'nickname': 'Player1', 'chips': 1000, 'status': 'active', 'cards': [], 'bet': 0},
            {'id': '2', 'nickname': 'Player2', 'chips': 1000, 'status': 'active', 'cards': [], 'bet': 0}
        ]
        game = PokerGame(players)
        game_state = game.start_game()
        
        assert game.game_state == 'playing'
        assert game_state['current_round'] == 'preflop'
        assert len(game_state['community_cards']) == 0
        assert all(len(player['cards']) == 2 for player in players)
    
    def test_hand_ranking(self):
        # 创建一些测试牌型
        game = PokerGame([])
        
        # 测试高牌
        high_card = [
            Card('♠', '2'),
            Card('♥', '4'),
            Card('♦', '6'),
            Card('♣', '8'),
            Card('♠', '10')
        ]
        high_card_rank = game.rank_hand(high_card)
        assert high_card_rank[0] == 1
        
        # 测试一对
        one_pair = [
            Card('♠', '2'),
            Card('♥', '2'),
            Card('♦', '6'),
            Card('♣', '8'),
            Card('♠', '10')
        ]
        one_pair_rank = game.rank_hand(one_pair)
        assert one_pair_rank[0] == 2
        
        # 测试两对
        two_pair = [
            Card('♠', '2'),
            Card('♥', '2'),
            Card('♦', '6'),
            Card('♣', '6'),
            Card('♠', '10')
        ]
        two_pair_rank = game.rank_hand(two_pair)
        assert two_pair_rank[0] == 3
        
        # 测试三条
        three_of_a_kind = [
            Card('♠', '2'),
            Card('♥', '2'),
            Card('♦', '2'),
            Card('♣', '8'),
            Card('♠', '10')
        ]
        three_of_a_kind_rank = game.rank_hand(three_of_a_kind)
        assert three_of_a_kind_rank[0] == 4
        
        # 测试顺子
        straight = [
            Card('♠', '2'),
            Card('♥', '3'),
            Card('♦', '4'),
            Card('♣', '5'),
            Card('♠', '6')
        ]
        straight_rank = game.rank_hand(straight)
        assert straight_rank[0] == 5
        
        # 测试同花
        flush = [
            Card('♠', '2'),
            Card('♠', '4'),
            Card('♠', '6'),
            Card('♠', '8'),
            Card('♠', '10')
        ]
        flush_rank = game.rank_hand(flush)
        assert flush_rank[0] == 6
        
        # 测试葫芦
        full_house = [
            Card('♠', '2'),
            Card('♥', '2'),
            Card('♦', '2'),
            Card('♣', '6'),
            Card('♠', '6')
        ]
        full_house_rank = game.rank_hand(full_house)
        assert full_house_rank[0] == 7
        
        # 测试四条
        four_of_a_kind = [
            Card('♠', '2'),
            Card('♥', '2'),
            Card('♦', '2'),
            Card('♣', '2'),
            Card('♠', '10')
        ]
        four_of_a_kind_rank = game.rank_hand(four_of_a_kind)
        assert four_of_a_kind_rank[0] == 8
        
        # 测试同花顺
        straight_flush = [
            Card('♠', '2'),
            Card('♠', '3'),
            Card('♠', '4'),
            Card('♠', '5'),
            Card('♠', '6')
        ]
        straight_flush_rank = game.rank_hand(straight_flush)
        assert straight_flush_rank[0] == 9
        
        # 测试皇家同花顺
        royal_flush = [
            Card('♠', '10'),
            Card('♠', 'J'),
            Card('♠', 'Q'),
            Card('♠', 'K'),
            Card('♠', 'A')
        ]
        royal_flush_rank = game.rank_hand(royal_flush)
        assert royal_flush_rank[0] == 10

if __name__ == '__main__':
    pytest.main(['-v', __file__])