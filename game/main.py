import pygame
import asyncio
import random
import math


# Monte Carlo Tree Search Connect 4
# numpy replaced with math module for browser compatibility


class GameState:
    def __init__(self, board, player=None):
        self.board = board
        self.total = 0
        self.visits = 0
        self.player = player

        self.parent = None
        self.children = []
        self.leaf = False

        if hasWon(self.board, userPlayer):
            self.total = -50
            self.visits = 0
            self.leaf = True
        elif hasWon(self.board, getNextPlayer(userPlayer)):
            self.total = 50
            self.visits = 0
            self.leaf = True

    def setParent(self, parentState):
        self.parent = parentState
        self.player = getNextPlayer(parentState.player)
        parentState.addChild(self)
        if hasWon(self.board, userPlayer):
            self.total = -50
            self.visits = 0
            self.leaf = True
        elif hasWon(self.board, getNextPlayer(userPlayer)):
            self.total = 50
            self.visits = 0
            self.leaf = True

    def addChild(self, childState):
        self.children.append(childState)

    def roll(self):
        if self.leaf:
            self.visits = -1
            return self.total
        return simulate(self.board, getNextPlayer(self.player))

    def addToTotal(self, newValue):
        self.total += newValue
        if self.parent is None:
            return
        else:
            self.parent.addToTotal(newValue)

    def addVisit(self):
        self.visits += 1
        if self.parent is None:
            return
        else:
            self.parent.addVisit()

    def calculateUCBI(self):
        if self.visits == float("inf"):
            return float("inf")

        if self.visits == 0:
            if self.player != userPlayer:
                return -float("inf")
            return float("inf")

        else:
            try:
                exploitationValue = self.total / self.visits
            except:
                exploitationValue = self.total // self.visits

            try:
                explorationValue = 50 * math.sqrt(
                    math.log(self.parent.visits) / self.visits
                )
            except:
                explorationValue = 0

            if self.player != userPlayer:
                explorationValue *= -1

            try:
                return exploitationValue + explorationValue
            except:
                return 1 * 10**200

    def getChildrenUCBIs(self):
        childScores = []
        for child in self.children:
            childScores.append(child.calculateUCBI())
        return childScores

    def findHighestUCBILeaf(self):
        if self.visits == 0 and self.parent is not None:
            return self

        if self.children == []:
            self.expand()
            try:
                return self.children[0]
            except:
                return self

        else:
            UCBIs = self.getChildrenUCBIs()
            favoriteChild = 0

            if self.player != userPlayer:
                maxVal = UCBIs[0]
                for childNum in range(len(UCBIs)):
                    if UCBIs[childNum] > maxVal:
                        favoriteChild = childNum
                        maxVal = UCBIs[childNum]
            else:
                minVal = UCBIs[0]
                for childNum in range(len(UCBIs)):
                    if UCBIs[childNum] < minVal:
                        favoriteChild = childNum
                        minVal = UCBIs[childNum]

            return self.children[favoriteChild].findHighestUCBILeaf()

    def expand(self):
        nextMoves = getNextMoves(self.board, self.player)
        for nextState in nextMoves:
            newState = GameState(getBoardCopy(nextState))
            newState.setParent(self)


class MCTree:
    def __init__(self, start):
        self.root = start
        self.root.expand()

    def iterate(self):
        leafToUpdate = self.root.findHighestUCBILeaf()
        score = leafToUpdate.roll()
        leafToUpdate.addToTotal(score)
        leafToUpdate.addVisit()

    async def makeChoice(self, iterations):
        for iteration in range(iterations):
            self.iterate()
            # Yield to the browser event loop every 50 iterations
            # to prevent the tab from freezing
            if iteration % 50 == 0:
                await asyncio.sleep(0)

        childScores = []
        for child in self.root.children:
            try:
                childScores.append(child.total / child.visits)
            except:
                childScores.append(child.total)

        approved = 0
        try:
            maxVal = childScores[0]
            for item in range(len(childScores)):
                if childScores[item] > maxVal:
                    approved = item
                    maxVal = childScores[item]
            return [self.root.children[approved].board, maxVal]
        except:
            return [self.root.children[0].board, 50]


# Global state
turn = "R"
userPlayer = "Y"


def getBoardCopy(board):
    boardCopy = []
    for row in board:
        boardCopy.append(row.copy())
    return boardCopy


def hasMovesLeft(board):
    for row in range(6):
        for col in range(7):
            if board[row][col] == "_":
                return True
    return False


def makeMove(currentBoard, col, symbol):
    firstEmptyRow = 0
    while currentBoard[firstEmptyRow + 1][col] == "_":
        firstEmptyRow += 1
        if firstEmptyRow == 5:
            break
    currentBoard[firstEmptyRow][col] = symbol
    return currentBoard


def getNextMoves(currentBoard, player):
    nextMoves = []
    for col in range(7):
        if currentBoard[0][col] == "_":
            boardCopy = getBoardCopy(currentBoard)
            boardCopy = makeMove(boardCopy, col, player)
            nextMoves.append(boardCopy)
    return nextMoves


def hasWon(board, player):
    # Horizontal
    for startRow in range(6):
        for startCol in range(4):
            if (
                board[startRow][startCol] == player
                and board[startRow][startCol + 1] == player
                and board[startRow][startCol + 2] == player
                and board[startRow][startCol + 3] == player
            ):
                return True

    # Vertical
    for startRow in range(3):
        for startCol in range(7):
            if (
                board[startRow][startCol] == player
                and board[startRow + 1][startCol] == player
                and board[startRow + 2][startCol] == player
                and board[startRow + 3][startCol] == player
            ):
                return True

    # Diagonal up
    for startRow in range(3, 6):
        for startCol in range(4):
            if (
                board[startRow][startCol] == player
                and board[startRow - 1][startCol + 1] == player
                and board[startRow - 2][startCol + 2] == player
                and board[startRow - 3][startCol + 3] == player
            ):
                return True

    # Diagonal down
    for startRow in range(3):
        for startCol in range(4):
            if (
                board[startRow][startCol] == player
                and board[startRow + 1][startCol + 1] == player
                and board[startRow + 2][startCol + 2] == player
                and board[startRow + 3][startCol + 3] == player
            ):
                return True

    return False


def getNextPlayer(currentPlayer):
    if currentPlayer == "R":
        return "Y"
    return "R"


def simulate(currentBoard, player):
    currentPlayer = getNextPlayer(player)
    boardCopy = getBoardCopy(currentBoard)

    if hasWon(currentBoard, userPlayer):
        return -50
    elif hasWon(currentBoard, getNextPlayer(userPlayer)):
        return 50

    nextMoves = getNextMoves(boardCopy, currentPlayer)

    while nextMoves != []:
        roll = random.randint(1, len(nextMoves)) - 1
        boardCopy = nextMoves[roll]

        if hasWon(boardCopy, currentPlayer):
            break

        currentPlayer = getNextPlayer(currentPlayer)
        nextMoves = getNextMoves(boardCopy, currentPlayer)

    if hasWon(boardCopy, userPlayer):
        score = -50
    elif hasWon(boardCopy, getNextPlayer(userPlayer)):
        score = 50
    else:
        score = 0

    return score


def drawConnect4Board(board, screen, previous_move):
    colors = {"_": (200, 200, 200), "R": (227, 79, 79), "Y": (227, 200, 79)}

    screen.fill((86, 103, 179))

    for row in range(6):
        for col in range(7):
            pygame.draw.circle(screen, (0, 0, 0), (75 + col * 100, 100 + row * 100), 47)
            if (row, col) == previous_move:
                pygame.draw.circle(
                    screen, (255, 255, 255), (75 + col * 100, 100 + row * 100), 48
                )
            pygame.draw.circle(
                screen, colors[board[row][col]], (75 + col * 100, 100 + row * 100), 45
            )

    pygame.draw.line(screen, (0, 0, 0), (750, 0), (750, 750), 2)


async def main():
    pygame.init()

    screen = pygame.display.set_mode((1280, 750))
    pygame.display.set_caption("Connect 4 AI")

    computerWins = 0
    playerWins = 0

    board = [
        list("_______"),
        list("_______"),
        list("_______"),
        list("_______"),
        list("_______"),
        list("_______"),
    ]

    running = True
    computerTurn = False
    color = "Y"
    finished = False
    first = True
    computerText = ""
    thinking = False
    prevoius_move = None

    while running:
        # Make computer move
        if computerTurn and not first and not finished and not thinking:
            thinking = True
            tree = MCTree(GameState(board, turn))
            move = await tree.makeChoice(1000)
            board = move[0]
            color = "Y"

            if abs(move[1]) < 30:
                computerText = ""
            elif move[1] < 0:
                computerText = "I might lose..."
            else:
                computerText = "I'm gonna win :)"

            if hasWon(board, "R"):
                computerWins += 1
                finished = True
                computerText = "I won!"
                first = True

            computerTurn = False
            thinking = False

        if first:
            first = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

                if event.key == pygame.K_RETURN:
                    board = [
                        list("_______"),
                        list("_______"),
                        list("_______"),
                        list("_______"),
                        list("_______"),
                        list("_______"),
                    ]
                    computerTurn = False
                    color = "Y"
                    first = True
                    finished = False
                    computerText = ""
                    thinking = False

            elif event.type == pygame.MOUSEBUTTONDOWN:
                if thinking:
                    pass
                else:
                    pos = pygame.mouse.get_pos()

                    row = abs(pos[1] - 55) // 100
                    col = abs(pos[0] - 30) // 100

                    if computerTurn:
                        color = "R"
                    else:
                        color = "Y"

                    if col <= 6 and board[0][col] == "_" and not finished:
                        for i in range(5, -1, -1):
                            if board[i][col] == "_":
                                previous_move = (i, col)
                                board[i][col] = color
                                computerTurn = not computerTurn
                                first = True
                                color = "R"

                                if i == 0:
                                    filled = True
                                    for c in range(7):
                                        if board[0][c] == "_":
                                            filled = False
                                    if filled:
                                        computerText = "It's a tie!"
                                        finished = True

                                if hasWon(board, "Y"):
                                    playerWins += 1
                                    finished = True
                                    computerText = "You win!"

                                break

        drawConnect4Board(board, screen, previous_move)

        # Draw UI text using default font (browser-safe)
        font_large = pygame.font.Font(None, 60)
        font_medium = pygame.font.Font(None, 40)

        text = font_large.render("Turn: ", True, (255, 255, 255))
        textBox = text.get_rect()
        textBox.center = (880, 90)
        screen.blit(text, textBox)

        colors_map = {"_": (200, 200, 200), "R": (227, 79, 79), "Y": (227, 200, 79)}

        pygame.draw.circle(screen, (0, 0, 0), (1000, 90), 47)
        pygame.draw.circle(screen, colors_map[color], (1000, 90), 45)

        text = font_medium.render(
            "Computer Wins: " + str(computerWins), True, (255, 255, 255)
        )
        textBox = text.get_rect()
        textBox.midleft = (800, 180)
        screen.blit(text, textBox)

        text = font_medium.render(
            "Player Wins: " + str(playerWins), True, (255, 255, 255)
        )
        textBox = text.get_rect()
        textBox.midleft = (800, 260)
        screen.blit(text, textBox)

        if thinking:
            text = font_medium.render("Thinking...", True, (200, 200, 255))
            textBox = text.get_rect()
            textBox.midleft = (800, 400)
            screen.blit(text, textBox)

        if computerText:
            text = font_large.render(computerText, True, (127, 184, 99))
            textBox = text.get_rect()
            textBox.midleft = (800, 500)
            screen.blit(text, textBox)

        if finished:
            text = font_medium.render(
                "Press ENTER to play again", True, (255, 255, 255)
            )
            textBox = text.get_rect()
            textBox.midleft = (800, 600)
            screen.blit(text, textBox)

        pygame.display.update()
        await asyncio.sleep(0)


asyncio.run(main())
