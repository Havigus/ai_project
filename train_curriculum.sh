#!/bin/bash
# Curriculum Learning: Train against Random, then Minimax
# This progressively increases difficulty for better learning

echo "=========================================="
echo "CURRICULUM LEARNING PIPELINE"
echo "=========================================="
echo ""

# Stage 1: Train against Random opponent (easy)
echo "Stage 1: Training against Random opponent as player 1(10,000 episodes)..."
python train_model.py \
    --rl-type basic \
    --episodes 10000 \
    --player-number 1 \
    --opponent random \
    --learning-rate 0.1 \
    --discount-factor 0.9 \
    --epsilon 0.2 \
    --eval-interval 1000 \
    --save models/rl_stage1_vs_random.pkl \
    --no-plot

echo "Stage 1: Training against Random opponent as player 2(10,000 episodes)..."
python train_model.py \
    --rl-type basic \
    --episodes 10000 \
    --player-number 2 \
    --opponent random \
    --learning-rate 0.1 \
    --discount-factor 0.9 \
    --epsilon 0.2 \
    --eval-interval 1000 \
    --load models/rl_stage1_vs_random.pkl \
    --save models/rl_stage1_vs_random.pkl \
    --no-plot

echo ""
echo "Stage 1 complete!"
echo ""

# Stage 2: Continue training against Minimax (hard)
echo "Stage 2: Training against Minimax opponent as player 1 (10,000 episodes)..."
echo "Loading model from Stage 1..."
python train_model.py \
    --rl-type basic \
    --episodes 10000 \
    --player-number 1 \
    --opponent minimax \
    --learning-rate 0.05 \
    --discount-factor 0.95 \
    --epsilon 0.1 \
    --eval-interval 1000 \
    --save models/rl_stage2_vs_minimax.pkl \
    --load models/rl_stage1_vs_random.pkl \
    --no-plot

echo "Stage 2: Training against Minimax opponent as player 2 (10,000 episodes)..."
python train_model.py \
    --rl-type basic \
    --episodes 10000 \
    --player-number 1 \
    --opponent minimax \
    --learning-rate 0.05 \
    --discount-factor 0.95 \
    --epsilon 0.1 \
    --eval-interval 1000 \
    --save models/rl_basic_training.pkl \
    --load models/rl_stage2_vs_minimax_.pkl \
    --no-plot

echo ""
echo "=========================================="
echo "CURRICULUM LEARNING COMPLETE!"
echo "=========================================="
echo "Final model saved to: models/rl_basic_training.pkl"
echo ""
