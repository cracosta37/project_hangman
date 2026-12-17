MAX_HEALTH = 7

# HANGMAN figures indexed by remaining health: HANGMAN[7] (first entry) is
# the complete figure at full health, HANGMAN[0] (last entry) is the empty
# gallows. Player.current_hangman_state() looks up HANGMAN[self.health].
HANGMAN = [    
    r"""     _______
    |       |
    |       O
    |       |
    |      /|\ 
    |       |
    |      / \ """,
    r"""     _______
    |       |
    |       O
    |       |
    |      /|\ 
    |       |
    |        \ """,
    r"""     _______
    |       |
    |       O
    |       |
    |      /|\ 
    |       |
    |          """,
    r"""     _______
    |       |
    |       O
    |       |
    |       |\ 
    |       |
    |          """,
    r"""     _______
    |       |
    |       O
    |       |
    |       | 
    |       |
    |          """,
    r"""     _______
    |       |
    |       O
    |       
    |          
    |        
    |          """,
    r"""     _______
    |       |
    |       
    |       
    |          
    |        
    |          """,
    r"""        
    |        
    |        
    |        
    |          
    |        
    |          """
]
