# RL Training Guide

## Quick Start

### Basic Training (Against Random Opponent)
```bash
python train_model.py --episodes 5000 --opponent random
```

### Training Against Minimax
```bash
python train_model.py --episodes 10000 --opponent minimax
```

### Using Different RL Algorithms
```bash
# Basic Q-learning (default)
python train_model.py --rl-type basic --episodes 5000

```

### Curriculum Learning (Recommended!)
```bash
./train_curriculum.sh
```

Or manually:
```bash
# Stage 1: Learn basics against random
python train_model.py --episodes 10000 --opponent random --save models/stage1.pkl

# Stage 2: Learn advanced strategy against minimax
python train_model.py --episodes 10000 --opponent minimax --load models/stage1.pkl --save models/rl_qtable_basic.pkl
```

## All Command-Line Arguments

```bash
python train_model.py --help
```

### Key Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--rl-type` | basic | RL algorithm: `basic` (more coming soon!) |
| `--episodes` | 5000 | Number of training episodes |
| `--opponent` | random | Opponent type: `random` or `minimax` |
| `--player-number` | 1 | RL position: `1`=first/O, `2`=second/X |
| `--learning-rate` | 0.1 | Alpha (α): How much to update Q-values (0-1) |
| `--discount-factor` | 0.9 | Gamma (γ): Importance of future rewards (0-1) |
| `--epsilon` | 0.1 | Exploration rate: 0=greedy, 1=random |
| `--eval-interval` | 500 | Evaluate every N episodes |
| `--eval-games` | 200 | Games to play during evaluation |
| `--save` | models/rl_qtable_basic.pkl | Where to save trained model |
| `--load` | None | Load existing model (for curriculum learning) |
| `--no-plot` | False | Skip showing training plot |

## Training Examples

### Fast Training (Testing)
```bash
python train_model.py --episodes 1000 --eval-interval 100
```

### Intensive Training (Better Performance)
```bash
python train_model.py --episodes 50000 --opponent random --epsilon 0.2
```

### High Exploration (More Learning)
```bash
python train_model.py --episodes 10000 --epsilon 0.3
```

### Low Exploration (Exploit Known Strategy)
```bash
python train_model.py --episodes 10000 --epsilon 0.05 --load models/rl_qtable_basic.pkl
```


## Understanding Hyperparameters

### Learning Rate (α)
- **High (0.3-0.5)**: Fast learning, unstable
- **Medium (0.1-0.2)**: Balanced (recommended)
- **Low (0.01-0.05)**: Slow, stable, good for fine-tuning

### Discount Factor (γ)
- **High (0.95-0.99)**: Values future rewards heavily
- **Medium (0.9)**: Balanced (recommended)
- **Low (0.5-0.8)**: Prefers immediate rewards

### Exploration Rate (ε)
- **High (0.3-0.5)**: More exploration, good for early training
- **Medium (0.1-0.2)**: Balanced
- **Low (0.0-0.05)**: Mostly exploitation, good for testing


## Troubleshooting

### Model not improving
- Increase episodes (50,000+)
- Increase exploration (ε = 0.2-0.3)
- Reduce learning rate (α = 0.05)

### Training too slow
- Use random opponent first
- Reduce eval-games (--eval-games 100)
- Reduce eval-interval (--eval-interval 1000)

### Want perfect play
- Train against minimax for 20,000+ episodes
- Use curriculum learning
- Set epsilon to 0.0 after training


