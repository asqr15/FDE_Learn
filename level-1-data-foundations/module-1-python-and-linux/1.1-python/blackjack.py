import numpy as np
import pandas as pd
import random
from datetime import datetime, timezone

class card_suit_generate:
  
    __card_suit_values = {'A':[1,11], '2':[2], '3':[3], '4':[4], '5':[5], '6':[6], '7':[7], '8':[8], '9':[9], '10':[10], 'K':[10], 'Q':[10], 'J':[10]}
    __card_suit_symbol = {"hearts": "\u2665", "diamonds": "\u2666", "spades": "\u2660", "clubs": "\u2663"}
    __card_suit_colour = {"hearts": "\033[91m", "diamonds": "\033[91m", "spades": "\033[30m", "clubs": "\033[30m"}
    __card_suit_bg_colour = {"white": "\033[47m", "reset": "\033[0m"}
    
    def __init__(self):
        """initialize the Class"""
        self.__card_suit = {}

    @property
    def card_suit_values(self):
        """Return the Suit Values, Abstracted so it cannot be changed"""
        return self.__card_suit_values
  
    def suit(self):
        """Generate the Single Suit of cards with its values, Printable Colour Cards"""
        for card_symbol in card_suit_generate.__card_suit_symbol:
            for card_name in card_suit_generate.__card_suit_values:
                card_suit_key = card_symbol+'__'+card_name
                card_suit_value = card_suit_generate.__card_suit_values[card_name]
                card_suit_card = card_suit_generate.__card_suit_bg_colour["white"] + card_name + card_suit_generate.__card_suit_colour[card_symbol] + card_suit_generate.__card_suit_symbol[card_symbol] + card_suit_generate.__card_suit_bg_colour["reset"]
                card_suit_attributes = [card_suit_value]
                card_suit_attributes.append(card_suit_card)
                self.__card_suit[card_suit_key] = card_suit_attributes
        return self.__card_suit
  
    @property
    def card_suit(self):
        """Return the card suit, Abstracted so it cannot be changed"""
        return self.__card_suit

  
    def __str__(self):
        """Default Description"""
        return (f"This Set to Generate a Single suit of card")


class create_deck :
    count = 0
    """Wit the Suits provided, Gets number of Suits to form deck from user and dublicate the suits to create a deck"""
    def __init__(self):
        self.__card_deck = []

    @property
    def card_suit(self):
        """Getter method to get the suit from Card Suit Class"""
        return self.__card_suit

    @property
    def card_deck(self):
        """Getter method for the Final Deck with no of Suits"""
        return self.__card_deck

    def generate_deck(self, no_of_suits, card_suit_generate, need_shuffle = True):
        """Generate the Card Deck with no of suits provided"""
        self.card_suit_generate = card_suit_generate
        self.__no_of_suits = no_of_suits
        self.__need_shuffle = need_shuffle

        while create_deck.count < self.__no_of_suits :
            for card in self.card_suit_generate:
                self.__card_deck.append(card)
            create_deck.count = create_deck.count+1
            if self.__need_shuffle == True:
                random.shuffle(self.__card_deck)
        return self.__card_deck

    @property
    def no_of_suits(self):
        """Getter method to get the no of Suits"""
        return self.__no_of_suits
  
    @property
    def need_shuffle(self):
        """Getter method to request for shuffle the deck"""
        return self.__need_shuffle



class blackjack_game:
    def __init__(self,no_of_players, generate_deck, suit):
        self.__no_of_players = no_of_players
        self.__generate_deck = generate_deck
        self.__suit = suit
        self.__start_game = False
        self.__player_list = ['dealer']
        self.cards_in_hand = {'dealer':[]}

    def get_player_data(self):
        for player_id in range(self.__no_of_players):
            player_input = input(f'Enter name for Player {player_id}: ')
            self.__player_list.append(player_input)

    def draw_card(self, player_name, is_faceup = True):
        self.player_name = player_name
        self.is_faceup = is_faceup
        draw_card_id = self.__generate_deck.pop()
        if self.player_name in self.__player_list and self.player_name in self.cards_in_hand:
            self.cards_in_hand[self.player_name].append(draw_card_id) #add card to existing cards in hand
        elif self.player_name in self.__player_list:
            self.cards_in_hand[self.player_name] = [draw_card_id] #create new player and server 1st card
        else:
            self.__generate_deck.append(draw_card_id) #Put drawn card back
        if self.is_faceup:
            return ({self.player_name: draw_card_id})
        else:
            return ({self.player_name: "***"})
        
    def start_game(self):
        if self.__start_game == False:
            self.__start_game = True
            for players in self.__player_list:
                self.draw_card(players, True)
        return self.__start_game

    def end_game(self):
        if self.__start_game == True:
            self.__start_game = False
        return self.__start_game

    def get_player_score(self,player_name):
        self.player_name = player_name
        self.card_ids = self.cards_in_hand[self.player_name]
        self.display_card = []
        self.__score = 0
        for card_id in self.card_ids:
            self.display_card.append(self.__suit[card_id][0])


        for score_value in self.display_card:
            if len(score_value) == 1:
                self.__score = self.__score + sum(score_value)

        for score_value in self.display_card:    
            if len(score_value) > 1:
                if self.__score + max(score_value) > 21:
                    self.__score = self.__score + min(score_value)
                else:
                    self.__score = self.__score + max(score_value)
        return {self.player_name: self.__score}

    

    def get_player_displaycard(self, player_name ):
        self.player_name = player_name
        self.card_ids = self.cards_in_hand[self.player_name]
        self.display_card = []
        for card_id in self.card_ids:
            self.display_card.append(self.__suit[card_id][1])
        return {self.player_name: self.display_card}

    def game_play(self):
        self.__player_status = {}
        if self.__start_game == False:
            self.get_player_data()
            self.start_game()
            for player in self.__player_list:
                if player != 'dealer':
                    self.__player_status[player] = 1
                print(self.get_player_score(player))
                print(" ".join(self.get_player_displaycard(player)[player]))

            while 1 in self.__player_status.values():
                for player in self.__player_list:
                    if player != 'dealer' and self.__player_status[player] == 1:
                        print(self.get_player_score(player))
                        print(" ".join(self.get_player_displaycard(player)[player]))
                        player_hit_stand = input(f'Hello! {player}, Do you wish to Hit or Stand. Press "H" or "S": ')
                        if player_hit_stand.lower() == 'h':
                            self.draw_card(player, True)
                            print(self.get_player_score(player))
                            print(" ".join(self.get_player_displaycard(player)[player]))
                            if sum(self.get_player_score(player).values()) > 21:
                                self.__player_status[player] = -1
                            else:
                                self.__player_status[player] = 1
                        else:
                            self.__player_status[player] = 0

            for player in self.__player_list:
                    print(self.get_player_score(player))
                    print(" ".join(self.get_player_displaycard(player)[player]))
                    while player == 'dealer' and sum(self.get_player_score(player).values()) <=17:
                        self.draw_card(player, True)
                    print(self.get_player_score(player))
                    print(" ".join(self.get_player_displaycard(player)[player]))

            self.end_game()
            
                        
            


no_of_players = 2          
delta_table_suit_init = card_suit_generate()
delta_table_deck_init = create_deck()

delta_table_suit = delta_table_suit_init.suit()
delta_table_deck = delta_table_deck_init.generate_deck(no_of_players,delta_table_suit,True)

delta_table_blackjack_game = blackjack_game(no_of_players, delta_table_deck, delta_table_suit)

delta_table_blackjack_game.game_play()


        

# astro_table_suit_provided = card_suit_generate()
# astro_table_deck_provided = create_deck()
# astro_table_suit = astro_table_suit_provided.suit()
# astro_table_deck = astro_table_deck_provided.generate_deck(3,astro_table_suit,True)

# astro_table = blackjack_game(3,astro_table_deck,astro_table_suit)

# print(astro_table_deck)


# astro_table.get_player_data()
# print(astro_table.start_game())

# aakash = astro_table.get_player_displaycard('aakash')
# dealer = astro_table.get_player_displaycard('dealer')


# print (f'player: {'aakash'} has {" ".join(aakash['aakash'])}')
# print(astro_table.draw_card('aakash'))
# aakash = astro_table.get_player_displaycard('aakash')
# print(aakash)
# print (f'player: {'aakash'} has {" ".join(aakash['aakash'])}')
# print(astro_table.get_player_score('aakash'))
# print (f'player: {'dealer'} has {" ".join(dealer['dealer'])}')
# print(astro_table.get_player_score('dealer'))