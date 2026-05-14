# ==============================CS-199==================================
# FILE:			MyAI.py
#
# AUTHOR: 		Santhosh Uppu and Ruthwik Jakkula
#
# DESCRIPTION:	This file contains the MyAI class. You will implement your
#				agent in this file. You will write the 'getAction' function,
#				the constructor, and any additional helper functions.
#
# NOTES: 		- MyAI inherits from the abstract AI class in AI.py.
#
#				- DO NOT MAKE CHANGES TO THIS FILE.
# ==============================CS-199==================================

from AI import AI
from Action import Action


class MyAI( AI ):

    def __init__(self, rowDimension, colDimension, totalMines, startX, startY):

        self._rowDimension = rowDimension
        self._colDimension = colDimension
        self._totalMines   = totalMines

        self._board    = [[None]*rowDimension for _ in range(colDimension)]
        self._flagged  = [[False]*rowDimension for _ in range(colDimension)]
        self._covered  = [[True]*rowDimension  for _ in range(colDimension)]

        self._safeQueue = []
        self._mineQueue = []

        self._lastX = startX
        self._lastY = startY
        self._covered[startX][startY] = False

        
    def getAction(self, number: int) -> "Action Object":
        x, y = self._lastX, self._lastY
        self._board[x][y]   = number
        self._covered[x][y] = False

        self._analyse()

        while self._mineQueue:
            mx, my = self._mineQueue.pop()
            if self._covered[mx][my] and not self._flagged[mx][my]:
                self._flagged[mx][my] = True
                self._lastX, self._lastY = mx, my
                return Action(AI.Action.FLAG, mx, my)

        while self._safeQueue:
            sx, sy = self._safeQueue.pop()
            if self._covered[sx][sy] and not self._flagged[sx][sy]:
                self._lastX, self._lastY = sx, sy
                return Action(AI.Action.UNCOVER, sx, sy)

        for cx in range(self._colDimension):
            for cy in range(self._rowDimension):
                if self._covered[cx][cy] and not self._flagged[cx][cy]:
                    self._lastX, self._lastY = cx, cy
                    return Action(AI.Action.UNCOVER, cx, cy)

        return Action(AI.Action.LEAVE)

    def _neighbours(self, x, y):
        """Return all valid (nx, ny) neighbours of (x, y)."""
        result = []
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                nx, ny = x + dx, y + dy
                if 0 <= nx < self._colDimension and 0 <= ny < self._rowDimension:
                    result.append((nx, ny))
        return result

    def _analyse(self):
        """
        For every uncovered numbered tile, apply two rules:
          Rule 1 — if flagged-neighbours == hint:
                   all remaining covered neighbours are safe.
          Rule 2 — if covered-unflagged-neighbours == hint - flagged:
                   all remaining covered neighbours are mines.
        """
        for x in range(self._colDimension):
            for y in range(self._rowDimension):
                if self._covered[x][y] or self._board[x][y] is None:
                    continue
                hint = self._board[x][y]
                if hint == 0:
                    for nx, ny in self._neighbours(x, y):
                        if self._covered[nx][ny] and not self._flagged[nx][ny]:
                            if (nx, ny) not in self._safeQueue:
                                self._safeQueue.append((nx, ny))
                    continue

                nbrs          = self._neighbours(x, y)
                flagged_nbrs  = [(nx,ny) for nx,ny in nbrs if self._flagged[nx][ny]]
                covered_nbrs  = [(nx,ny) for nx,ny in nbrs
                                 if self._covered[nx][ny] and not self._flagged[nx][ny]]

                if len(flagged_nbrs) == hint:
                    for nx, ny in covered_nbrs:
                        if (nx, ny) not in self._safeQueue:
                            self._safeQueue.append((nx, ny))

                if len(covered_nbrs) == hint - len(flagged_nbrs) and covered_nbrs:
                    for nx, ny in covered_nbrs:
                        if (nx, ny) not in self._mineQueue:
                            self._mineQueue.append((nx, ny))
