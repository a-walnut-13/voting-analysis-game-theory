import math
import heapq
import pandas as pd

def apportionment(file, outputFile, nameCol, popCol, startRow, numFooters):
    datafile = pd.read_excel(file)
    datafile = datafile.iloc[startRow - 1:]
    datafile = datafile.iloc[:-numFooters]

    # Clean population column
    datafile.iloc[:, popCol] = (
        datafile.iloc[:, popCol]
        .astype(str)
        .str.replace(",", "", regex=False)
        .astype(int)
    )

    states = dict(zip(datafile.iloc[:, nameCol], datafile.iloc[:, popCol]))
    seats = {state: 1 for state in states}
    heap = []

    for state, pop in states.items():
        priority = pop / math.sqrt(1 * 2)
        heapq.heappush(heap, (-priority, state))

    totalSeats = 435
    assigned = len(states)  # already gave 1 seat each

    while assigned < totalSeats:
        priority, state = heapq.heappop(heap)
        
        seats[state] += 1
        assigned += 1
        
        n = seats[state]
        pop = states[state]
        
        new_priority = pop / math.sqrt(n * (n + 1))
        heapq.heappush(heap, (-new_priority, state))

        # for state, s in sorted(seats.items(), key=lambda x: -x[1]):
        #     print(state, s)
        
    electoral_votes = {state: seats[state] + 2 for state in seats}

    output_df = pd.DataFrame({
        "State": list(electoral_votes.keys()),
        "House Seats": list(seats.values()),
        "Electoral Votes": list(electoral_votes.values())
    })

    # output_df = output_df.sort_values(by="Electoral Votes", ascending=False)
    output_df.to_excel(outputFile, index=False)

    return output_df

apportionment("apportionment-2020-table01.xlsx", "ElectoralApportionment.xlsx", 0, 1, 4, 2) # put startrow - 1
apportionment("vote04a_2024_thousand.xlsx", "RegVoterApportionment.xlsx", 0, 3, 6, 6) # put startrow - 1, colrow - 1
apportionment("vote04a_2024_thousand.xlsx", "EligibleVoterApportionment.xlsx", 0, 2, 6, 6) # put startrow - 1, colrow - 1