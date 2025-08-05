from concurrent.futures import ProcessPoolExecutor, as_completed
import random, time, statistics, math
import matplotlib.pyplot as plt

KNOCK_ROUND = 3
PLAYERS = 16
MAX_CYCLES = 25
ITERATIONS = 100000
HOUSE_RULES = True
GRAPH = True

# the purpose of this program is to determine the optimal average and safe values in which a player should knock to get the most players based on the hand

# generate player hands
def generate_base_hands():
   player_hands = []
   x = 0
   for x in range(PLAYERS):
      player_hands.append([[0, 0], [0, 0], [0, 0]])
   return player_hands

# generate shuffled deck
def generate_deck():
   deck = []
   for y in range(1, 14):
      for x in range(4):
         deck.append([x, y])

   random.shuffle(deck)
   return deck

# 
def refresh_deck(player_hands):
   deck = generate_deck()
   for hand in player_hands:
      for card in hand:
         try:
            deck.remove(card)
         except Exception:
            continue
   return deck

# 
def deal(player_hands, deck):
   for i in range(0, len(player_hands[0])):
      for j in range(len(player_hands)):
         player_hands[j][i] = deck.pop()
   drop_card = deck.pop()
   return player_hands, deck, drop_card

# 
def cycle(player_hands, deck, drop_card, round_no):
   for j in range(round_no):
      for i in range(len(player_hands)):
         hand, deck, drop_card = pull_card(player_hands[i], deck, drop_card)
         player_hands[i] = hand
         if deck == []:
            deck = refresh_deck(player_hands)
   
   return player_hands, deck, drop_card

# 
def calculate_score_range(player_hands):
   player_scores = []
   for hand in player_hands:
      player_scores.append(calculate_score(hand))
   return min(player_scores), max(player_scores)

# 
def pull_card(hand, deck, drop_card):
   next_card = deck.pop()
   current_score = calculate_score(hand)
   scores = []
   for i in range(len(hand)):
      temp_hand = hand.copy()
      temp_hand[i] = next_card
      scores.append(calculate_score(temp_hand))
   for i in range(len(hand)):
      temp_hand = hand.copy()
      temp_hand[i] = drop_card
      scores.append(calculate_score(temp_hand))
   scores.append(current_score)

   index = scores.index(max(scores))

   # no change
   if (index == 6):
      drop_card = next_card

   elif (index > 2 and index < 6):
      temp_drop_card = hand[index - 3]
      hand[index - 3] = drop_card
      drop_card = temp_drop_card

   elif (index >= 0 and index < 3):
      drop_card = hand[index]
      hand[index] = next_card

   return hand, deck, drop_card

# 
def calculate_score(hand):
   if HOUSE_RULES:
      if (hand[0][1] == 2 and hand[1][1] == 2 and hand[2][1] == 2):  # three twos
         return 31

   else:
      if (hand[0][1] == hand[1][1] and hand[2][1] == hand[0][1]): # three of a kind
         return 30

   adj_hand = hand
   for i in range(3):   # face cards and aces are worth different values than listed
      if (adj_hand[i][1] == 1):
         adj_hand[i][1] = 11
      if (adj_hand[i][1] == 11):
         adj_hand[i][1] = 10
      if (adj_hand[i][1] == 12):
         adj_hand[i][1] = 10
      if (adj_hand[i][1] == 13):
         adj_hand[i][1] = 10

   scores = []
   score = adj_hand[0][1]
   if adj_hand[0][0] == adj_hand[1][0]:
      score += adj_hand[1][1]
   if adj_hand[0][0] == adj_hand[2][0]: 
      score += adj_hand[2][1]
   scores.append(score)

   score = adj_hand[1][1]
   if adj_hand[1][0] == adj_hand[0][0]:
      score += adj_hand[0][1]
   if adj_hand[1][0] == adj_hand[2][0]: 
      score += adj_hand[2][1]
   scores.append(score)

   score = adj_hand[2][1]
   if adj_hand[2][0] == adj_hand[0][0]:
      score += adj_hand[0][1]
   if adj_hand[2][0] == adj_hand[1][0]: 
      score += adj_hand[1][1]
   scores.append(score)

   return max(scores)

# 
def run_stats(round_no):
   current_iteration = 0
   loser = []
   winner = []
   while (current_iteration <= ITERATIONS):
      player_hands = generate_base_hands()
      deck = generate_deck()
      player_hands, deck, drop_card = deal(player_hands, deck)
      player_hands, deck, drop_card = cycle(player_hands, deck, drop_card, round_no)
      min_score, max_score = calculate_score_range(player_hands)
      loser.append(min_score)
      winner.append(max_score)
      current_iteration += 1

   skat = []
   for w in winner:
      if w == 31:
         skat.append(1)
      else:
         skat.append(0)
   
   skat_perc = statistics.mean(skat)
   avg_loser = statistics.mean(loser)
   std_dev = statistics.stdev(loser)

   if (not GRAPH):
      if KNOCK_ROUND == 1:
         print(loser)
      print("Average Losing Score: " + str(avg_loser))
   return avg_loser, std_dev, skat_perc

# 
def create_graph(results, std_dev, rounds, skat_perc):
   plt.figure(1)
   plt.plot(rounds, results, label = "Mean", color='orange')
   
   low_results = []
   high_results = []
   for i in range(len(results)):
      low_results.append(results[i] - std_dev[i])
      high_results.append(results[i] + std_dev[i])

   plt.plot(rounds, high_results, label = "Std Dev Above", linestyle='dashed', color='red')
   plt.plot(rounds, low_results, label = "Std Dev Below", linestyle='dashed', color='green')

   plt.xlabel('Round #')
   plt.ylabel('Avg. Minimum Score')
   plt.title('Skat Losing Score Simulation')
   plt.legend()
   plt.show()


   # scat odds graph
   plt.figure(2)
   plt.plot(rounds, skat_perc, color='blue')
   plt.xlabel('Round #')
   plt.ylabel('% Chance of Skat')
   plt.title('Skat Odds Simulation')
   plt.show()

# 
def main():
   start = time.time()
   
   if not GRAPH:
      run_stats(KNOCK_ROUND)
   else:
      results = []
      std_dev = []
      rounds = []
      skat_perc = []

      with ProcessPoolExecutor() as executor:
         futures = {executor.submit(run_stats, i): i for i in range(1, MAX_CYCLES)}
         results_map = {}
         for future in as_completed(futures):
            i = futures[future]
            try:
               avg, dev, skperc = future.result()
               results_map[i] = (avg, dev, skperc)
            except Exception as e:
               print(f'Round {i} generated an exception: {e}')
         
         for i in range(1, MAX_CYCLES):
            avg, dev, skperc = results_map[i]
            results.append(avg)
            std_dev.append(dev)
            skat_perc.append(skperc)
            rounds.append(i)
      
      for k in range(len(skat_perc)):
         skat_perc[k] = skat_perc[k] * 100

      create_graph(results, std_dev, rounds, skat_perc)

      print(f"Round ## | Average | Std Dev | Skat %")
      for i in range(len(results)):
         if i < 9:
            print(f"Round  {i + 1} | {str.format("{0:.3f}", results[i])}  | {str.format("{0:.3f}", std_dev[i])}   | {str.format("{0:.3f}", skat_perc[i])}%")
         else:
            print(f"Round {i + 1} | {str.format("{0:.3f}", results[i])}  | {str.format("{0:.3f}", std_dev[i])}   | {str.format("{0:.3f}", skat_perc[i])}%")

   end = time.time()
   print(f"Time elapsed: {str.format("{0:.3f}", end - start)} seconds")


if __name__ == "__main__":
   main()