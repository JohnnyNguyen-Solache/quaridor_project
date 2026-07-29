import copy
import time
from collections import deque

DIRECTIONS = {
    'U': (-1, 0),
    'D': (1, 0),
    'L': (0, -1),
    'R': (0, 1),
}


class Player1AI:

    def shortest_path_length(self, game, start, goal_row):
        if start[0] == goal_row:
            return 0

        visited = {start}
        queue = deque([(start, 0)])
        while queue:
            pos, dist = queue.popleft()
            for (d,) in game.get_legal_directions(pos):
                dr, dc = DIRECTIONS[d]
                npos = (pos[0] + dr, pos[1] + dc)
                if npos[0] == goal_row:
                    return dist + 1
                if npos not in visited:
                    visited.add(npos)
                    queue.append((npos, dist + 1))
        return None

    def choose_best_move(self, game, me, opponent, my_goal_row, opp_goal_row, time_limit=2.0):
        start_time = time.time()

        legal_moves = game.get_legal_moves()
        if not legal_moves:
            return None

        best_move = legal_moves[0]
        best_score = float('-inf')

        move_moves = [m for m in legal_moves if m[0] in DIRECTIONS]
        wall_moves = [m for m in legal_moves if m[0] not in DIRECTIONS]
        ordered_moves = move_moves + wall_moves

        for move in ordered_moves:
            if time.time() - start_time > time_limit:
                break

            sim = copy.deepcopy(game)
            if move[0] in DIRECTIONS:
                sim.move_player(move)
            else:
                sim.place_wall(move)

            my_new_pos = sim.player_positions[me]
            opp_new_pos = sim.player_positions[opponent]

            if my_new_pos[0] == my_goal_row:
                return move

            my_dist_after = self.shortest_path_length(sim, my_new_pos, my_goal_row)
            opp_dist_after = self.shortest_path_length(sim, opp_new_pos, opp_goal_row)

            if my_dist_after is None or opp_dist_after is None:
                continue

            score = (opp_dist_after - my_dist_after) * 10

            if time.time() - start_time < time_limit * 0.8:
                opp_best_reply = None
                for (d,) in sim.get_legal_directions(opp_new_pos):
                    dr, dc = DIRECTIONS[d]
                    npos = (opp_new_pos[0] + dr, opp_new_pos[1] + dc)
                    reply_dist = self.shortest_path_length(sim, npos, opp_goal_row)
                    if reply_dist is not None and (
                        opp_best_reply is None or reply_dist < opp_best_reply
                    ):
                        opp_best_reply = reply_dist
                if opp_best_reply is not None:
                    score -= opp_best_reply * 2


            if move[0] not in DIRECTIONS:
                score -= 0.5

            if score > best_score:
                best_score = score
                best_move = move

        return best_move

    def get_move(self, game):
        start = time.time()
        move = self.choose_best_move(
            game,
            me="P1",
            opponent="P2",
            my_goal_row=0,
            opp_goal_row=game.board_size - 1,
            time_limit=2.0,
        )

        return move