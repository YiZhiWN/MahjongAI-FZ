# -*- coding: utf-8 -*-
"""Decision Assistant Module - Discard Advice Engine"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from typing import List, Tuple, Optional, Dict
import random
from src.game_logic import (
    HandTiles, MahjongTile, check_ting, check_win,
    evaluate_discard_risk, calculate_win_probability
)
from src.opponent_model import OpponentModel


class DecisionEngine:
    """Decision Engine - Generate discard advice"""

    def __init__(self):
        self.min_step = 0

    def get_discard_advice(
        self,
        hand_tiles: HandTiles,
        opponent_model: OpponentModel,
        remaining_tiles: Dict[str, int]
    ) -> Tuple[str, float, str]:
        tiles = hand_tiles.tiles

        # Check if already ting (ready to win)
        is_ting, ting_tiles = check_ting(tiles)
        if is_ting:
            return self._handle_ting_state(ting_tiles, remaining_tiles)

        # Check near-ting
        near_ting, near_tiles = self._check_near_ting(tiles)

        # Evaluate each possible discard
        candidate_tiles = []
        opponent_info = []

        for pid in [1, 2, 3]:
            player = opponent_model.players.get(pid)
            if player:
                opponent_info.append({
                    'is_ting': player.is_ting,
                    'ting_tiles': player.ting_tiles,
                    'discard_history': player.discard_history
                })

        for tile_obj in tiles:
            tile_str = tile_obj.tile
            risk = evaluate_discard_risk(tile_str, opponent_info)
            value = self._evaluate_tile_value(tile_obj, tiles)
            score = risk * 0.6 + (1 - value) * 0.4

            candidate_tiles.append({
                'tile': tile_str,
                'score': score,
                'risk': risk,
                'value': value
            })

        candidate_tiles.sort(key=lambda x: x['score'])

        best = candidate_tiles[0] if candidate_tiles else None
        if best:
            win_prob = self._estimate_win_probability(hand_tiles, remaining_tiles, best['tile'])
            explanation = self._generate_explanation(
                best['tile'], best['risk'], win_prob, near_ting, near_tiles
            )
            return best['tile'], win_prob, explanation

        fallback = random.choice(tiles).tile
        return fallback, 0.0, "Random discard"

    def _handle_ting_state(
        self,
        ting_tiles: List[str],
        remaining_tiles: Dict[str, int]
    ) -> Tuple[str, float, str]:
        total_remaining = sum(remaining_tiles.values())
        if total_remaining > 0:
            win_cards = sum(remaining_tiles.get(t, 0) for t in ting_tiles)
            win_prob = win_cards / total_remaining
        else:
            win_prob = 0.0
        msg = f"Ting! Listening: {' '.join(ting_tiles[:6])}..."
        return "Ting", win_prob, msg

    def _check_near_ting(self, tiles: List[MahjongTile]) -> Tuple[bool, List[str]]:
        near_tiles = []
        for tile_obj in tiles:
            test_tiles = [t for t in tiles if t != tile_obj]
            test_tile_set = set([t.tile for t in test_tiles])

            for suit in ['m', 'p', 's']:
                for num in range(1, 10):
                    test = f"{num}{suit}"
                    if test not in test_tile_set:
                        is_win, _ = check_ting(test_tiles + [MahjongTile(test)])
                        if is_win:
                            near_tiles.append(test)

        near_ting = len(near_tiles) > 0
        return near_ting, near_tiles

    def _evaluate_tile_value(self, tile: MahjongTile, all_tiles: List[MahjongTile]) -> float:
        same_count = sum(1 for t in all_tiles if t.tile == tile.tile)
        value = 0.0

        if same_count >= 2:
            value += 0.5

        if tile.suit in ['m', 'p', 's']:
            neighbors = []
            if tile.number > 1:
                neighbors.append(f"{tile.number - 1}{tile.suit}")
            if tile.number < 9:
                neighbors.append(f"{tile.number + 1}{tile.suit}")

            neighbor_count = sum(1 for t in all_tiles if t.tile in neighbors)
            value += neighbor_count * 0.2

        if tile.is_honor():
            value += 0.3

        if tile.is_terminal():
            value += 0.1

        return min(1.0, value)

    def _estimate_win_probability(
        self,
        hand_tiles: HandTiles,
        remaining_tiles: Dict[str, int],
        discard_tile: str
    ) -> float:
        test_hand = HandTiles([t.tile for t in hand_tiles.tiles])
        test_hand.remove_tile(discard_tile)
        return calculate_win_probability(test_hand, remaining_tiles)

    def _generate_explanation(
        self,
        tile: str,
        risk: float,
        win_prob: float,
        near_ting: bool,
        near_tiles: List[str]
    ) -> str:
        parts = []

        if risk > 0.7:
            parts.append("HIGH RISK")
        elif risk > 0.3:
            parts.append("MEDIUM RISK")
        else:
            parts.append("SAFE")

        if near_ting:
            parts.append(f"NEAR {near_tiles[0] if near_tiles else '?'}")

        if win_prob > 0.3:
            parts.append(f"WIN {win_prob*100:.0f}%")

        return " | ".join(parts) if parts else "Normal"


if __name__ == "__main__":
    print("=" * 50)
    print("Test Decision Engine Module")
    print("=" * 50)

    hand = HandTiles(['1m', '2m', '3m', '5p', '6p', '7p', '8s', '8s', '1z', '1z', '3m', '4m', '5m', '2p'])

    opponent_model = OpponentModel()
    opponent_model.update_player_discard(1, '3m')
    opponent_model.update_player_discard(1, '5p')
    opponent_model.update_player_ting(2, ['1s', '4s', '7s'])

    remaining = {}
    for suit in ['m', 'p', 's']:
        for i in range(1, 10):
            remaining[f'{i}{suit}'] = 4
    for i in range(1, 8):
        remaining[f'{i}z'] = 4

    print("\n[1] Getting discard advice...")
    engine = DecisionEngine()
    result = engine.get_discard_advice(hand, opponent_model, remaining)

    print(f"    Recommend: {result[0]}")
    print(f"    Win prob: {result[1]*100:.1f}%")
    print(f"    Advice: {result[2]}")

    print("\n[2] Decision Engine test done!")
