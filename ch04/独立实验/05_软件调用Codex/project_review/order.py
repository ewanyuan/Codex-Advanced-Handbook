def validate(quantity):
    return type(quantity) is int and 1 <= quantity <= 99
