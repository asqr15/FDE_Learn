import random
class class_decks :
    def __init__(self, no_of_deck):
        self.no_of_deck = no_of_deck

    def method_card_deck (self, no_of_deck):

        card_suit_values = {'A':[1,11], '1':[1], '2':[2], '3':[3], '4':[4], '5':[5], '6':[6], '7':[7], '8':[8], '9':[9], '10':[10], 'K':[11], 'Q':[11], 'J':[11]}
        card_suit_symbol = {"hearts": "\u2665", "diamonds": "\u2666", "spades": "\u2660", "clubs": "\u2663"}
        card_suit_colour = {"hearts": "\033[91m", "diamonds": "\033[91m", "spades": "\033[30m", "clubs": "\033[30m"}
        card_suit_bg_colour = {"white": "\033[47m", "reset": "\033[0m"}

        card_suit = {}
        card_deck = []

        
        for card_symbol in card_suit_symbol:
            for card_name in card_suit_values:
                card_suit_key = card_symbol+'__'+card_name
                card_suit_value = card_suit_values[card_name]
                card_suit_card = card_suit_bg_colour["white"]+card_name+card_suit_colour[card_symbol]+card_suit_symbol[card_symbol]+card_suit_bg_colour["reset"]
                card_suit_attributes = [card_suit_value]
                card_suit_attributes.append(card_suit_card)
                card_suit[card_suit_key] = card_suit_attributes 
                # print(f"{card_suit_key} {card_suit_value}") 
                # print(f"{card_suit_card}")

        count = 0
        while count < no_of_deck :
            for card in card_suit:
                card_deck.append(card)
            count = count+1

        return card_deck, card_suit

    def method_shuffle_deck(self):
        deck,suit = self.method_card_deck(self.no_of_deck)
        random.shuffle(deck)
        return deck





table1 = class_decks(3)

deck = table1.method_shuffle_deck()

print(deck)
