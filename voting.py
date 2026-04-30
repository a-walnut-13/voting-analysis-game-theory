import pandas as pd 
import math
import itertools
import matplotlib.pyplot as plt

class State: 
    """
    U.S. State class
    Attributes: 
        name (str): The state's name
        registeredPopulation (int): The state's population of registered voters
        electoralVotes (int): The state's electoral votes
    """
    def __init__(self, i):
        self.name = voters.iloc[i+2, 0]
        self.allElectoralVotes = electorals.iloc[i+2, 1]
        self.eligElectoralVotes = electorals.iloc[i+2, 2]
        self.regElectoralVotes = electorals.iloc[i+2, 3]
        self.votedPopulation = voters.iloc[i+2,8]
        self.registeredPopulation = voters.iloc[i+2,3]
        self.turnoutRate = self.votedPopulation / self.registeredPopulation

    def __eq__(self, other):
        return isinstance(other, State) and self.name == other.name

    def __hash__(self):
        return hash(self.name)
    
    # def __str__(self):
    #     return f"{self.name}: {self.electoralVotes} EV, {self.registeredPopulation} voters"
    



# Current Electoral College
# print(total_reg_voters)
# Coalitions: 
# - every possible combination of states 
# Winning coalitions: 
# - states whose electoral college votes >= 65
# Check Shapley Shubik index and Banzhaf-Coleman 
# find index by state 
effective_power = {}




voters = pd.read_excel("vote04a_2024_swing_real.xlsx")
electorals = pd.read_excel("ElectoralCollegePlus.xlsx")
games = {
    "electoral": lambda s: s.allElectoralVotes,
    "eligible": lambda s: s.eligElectoralVotes,
    "registered": lambda s: s.regElectoralVotes
}
def quota(states, weight_func):
    return sum(weight_func(s) for s in states) / 2
# coalitions list
states = [State(i) for i in range(len(electorals) - 2)]

# totalPop = sum(s.registeredPopulation for s in states)
# popQuota = totalPop/2
allCoalitions = []
for r in range(len(states) + 1):
    for combo in itertools.combinations(states, r):
        allCoalitions.append(list(combo))

def v(coalition, weight_func, q):
    total = sum(weight_func(s) for s in coalition)
    return 1 if total >= q else 0
    
# print(sum(s.registeredPopulation for s in states))
def getShapley(state, states, weight_func):
    total = 0
    n = len(states)
    q = quota(states, weight_func)

    for r in range(n + 1):
        for S in itertools.combinations(states, r):
            if state not in S:
                continue

            S_without = [s for s in S if s != state]

            marginal = v(S, weight_func, q) - v(S_without, weight_func, q)

            weight = (
                math.factorial(len(S) - 1) *
                math.factorial(n - len(S)) /
                math.factorial(n)
            )

            total += marginal * weight

    return total

shapley_results = {
    "electoral": {},
    "eligible": {},
    "registered": {},
    "effective": {}
}

for s in states:
    shap_e = getShapley(s, states, lambda x: x.allElectoralVotes)
    shap_eg = getShapley(s, states, lambda x: x.eligElectoralVotes)
    shap_r = getShapley(s, states, lambda x: x.regElectoralVotes)

    shapley_results["electoral"][s.name] = shap_e
    shapley_results["eligible"][s.name] = shap_eg
    shapley_results["registered"][s.name] = shap_r
    shapley_results["effective"][s.name] = shap_e * s.turnoutRate

def plot_pie(data, title):
    labels = list(data.keys())
    values = list(data.values())

    plt.figure(figsize=(8, 8))
    plt.pie(values, labels=labels, autopct='%1.1f%%', startangle=140)
    plt.title(title)
    plt.axis("equal")
    plt.show()

def top_n_pie(data, title, n=8):
    sorted_items = sorted(data.items(), key=lambda x: -x[1])

    top = dict(sorted_items[:n])
    other = sum(v for _, v in sorted_items[n:])
    top["Other"] = other

    plot_pie(top, title)

plot_pie(shapley_results["electoral"], "Electoral College Shapley Power")
plot_pie(shapley_results["eligible"], "Eligible Voter Shapley Power")
plot_pie(shapley_results["registered"], "Registered Voter Shapley Power")
plot_pie(shapley_results["effective"], "Turnout-Adjusted Shapley Power")
top_n_pie(shapley_results["electoral"], "Electoral Shapley (Top States)")
top_n_pie(shapley_results["effective"], "Turnout-Adjusted Shapley (Top States)")