A = input("Room A (Dirty/Clean): ").capitalize()
B = input("Room B (Dirty/Clean): ").capitalize()
position = input("Vacuum position (A/B): ").upper()

while A == "Dirty" or B == "Dirty":
    print("\nCurrent position:", position)

    if position == "A":
        if A == "Dirty":
            A = "Clean"
            print("Action: SUCK - Room A cleaned")
        else:
            position = "B"
            print("Action: RIGHT - Move to Room B")
    else:
        if B == "Dirty":
            B = "Clean"
            print("Action: SUCK - Room B cleaned")
        else:
            position = "A"
            print("Action: LEFT - Move to Room A")

print("\nBoth rooms are clean!")
print("Room A:", A)
print("Room B:", B)
