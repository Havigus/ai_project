# Extensibility Guide - Adding New RL Algorithms

This guide explains how the training system is designed to be extensible and how to add new RL variants.

## Architecture Overview

The training system uses a **factory pattern** to create RL players, making it easy to add new algorithms without changing the core training logic.

```
train_model.py
    └── create_rl_player(rl_type, ...)
            ├── 'basic' → RLPlayerBasic
            ├── 'reward_shaping' → RLPlayerRewardShaping (you add this)
            └── 'double_q' → DoubleQLearning (you add this)
```

## Step-by-Step: Adding a New RL Algorithm

### Step 1: Create Your Player Class

**Option A: Start from template (recommended)**
```bash
cp players/rl_player_template.py players/rl_player_reward_shaping.py
```

**Option B: Start from scratch**

Your new RL player must:
1. Inherit from `RLPlayer` base class
2. Implement all required methods
3. Follow the same interface as `RLPlayerBasic`

**Required Methods:**
- `__init__(player_number, learning_rate, discount_factor, epsilon)`
- `get_move(game)` → returns (row, col)
- `learn(reward)` → updates model after game ends
- `reset_history()` → clears episode history
- `save(filepath)` → saves model to file
- `load(filepath)` → loads model from file
- `set_exploration(epsilon)` → adjusts exploration rate

**Example: Reward Shaping Player**

```python
# players/rl_player_reward_shaping.py
from players.rl_player_basic import RLPlayerBasic

class RLPlayerRewardShaping(RLPlayerBasic):
    """Q-learning with reward shaping for faster learning"""

    def learn(self, reward: float) -> None:
        """Modified learn with intermediate rewards"""

        for i in reversed(range(len(self.states_history))):
            state = self.states_history[i]
            action = self.actions_history[i]
            q_val = self.q_table.get((state, action), 0.0)

            if i == len(self.states_history) - 1:
                # Final state
                immediate_reward = reward
                next_q = 0.0
            else:
                # Intermediate states get shaped rewards
                immediate_reward = self.shape_reward(state, action)
                next_state = self.states_history[i+1]
                next_q = max(self.q_table.get((next_state, a), 0.0)
                           for a in range(9))

            new_q = q_val + self.learning_rate * (
                immediate_reward + self.discount_factor * next_q - q_val
            )
            self.q_table[(state, action)] = new_q

        self.states_history.clear()
        self.actions_history.clear()

    def shape_reward(self, state, action) -> float:
        """
        Provide intermediate rewards to speed up learning

        Examples:
        - Reward for blocking opponent's winning move
        - Reward for taking center square
        - Reward for creating winning opportunities
        """
        # TODO: Implement your reward shaping logic
        return 0.0  # Placeholder
```

### Step 2: Add to Player Factory

Edit `train_model.py` and update the `create_rl_player()` function:

```python
from players import RLPlayerBasic, RLPlayerRewardShaping  # Add import

def create_rl_player(rl_type, player_number, learning_rate,
                     discount_factor, epsilon):
    if rl_type == 'basic':
        return RLPlayerBasic(...)

    elif rl_type == 'reward_shaping':  # Add this
        return RLPlayerRewardShaping(
            player_number=player_number,
            learning_rate=learning_rate,
            discount_factor=discount_factor,
            epsilon=epsilon
        )

    else:
        raise ValueError(f"Unknown RL player type: {rl_type}")
```

### Step 3: Update Argument Parser

In `train_model.py`, add your new type to the choices:

```python
parser.add_argument(
    '--rl-type',
    type=str,
    choices=['basic', 'reward_shaping'],  # Add 'reward_shaping'
    default='basic',
    help='Type of RL algorithm to use'
)
```

### Step 4: Update Players Module (Optional but Recommended)

Edit `players/__init__.py` to export your new class:

```python
from players.rl_player_reward_shaping import RLPlayerRewardShaping

__all__ = [..., 'RLPlayerRewardShaping']
```

### Step 5: Use Your New Algorithm!

```bash
# Train with your new algorithm
python train_model.py --rl-type reward_shaping --episodes 10000

# Compare with basic
python train_model.py --rl-type basic --episodes 10000 --save models/basic.pkl
python train_model.py --rl-type reward_shaping --episodes 10000 --save models/shaped.pkl
```

## Ideas for New RL Algorithms

### 1. Reward Shaping
**Concept:** Give intermediate rewards during gameplay, not just at the end

**Benefits:**
- Faster learning
- Better credit assignment
- Can guide learning toward good strategies

**Example rewards:**
- +0.1 for blocking opponent's win
- +0.05 for taking center square first
- +0.2 for creating a winning opportunity

### 2. Double Q-Learning
**Concept:** Use two Q-tables to reduce overestimation bias

**Benefits:**
- More accurate Q-value estimates
- Better performance in some domains
- Reduces positive bias

### 3. SARSA (On-Policy Learning)
**Concept:** Update based on action actually taken, not max future action

**Difference from Q-learning:**
- Q-learning: off-policy (learns optimal policy)
- SARSA: on-policy (learns policy being followed)

### 4. Eligibility Traces (TD(λ))
**Concept:** Credit recent states more than distant ones

**Benefits:**
- Faster propagation of rewards
- More sample efficient
- Bridges Monte Carlo and TD learning

### 5. Prioritized Experience Replay
**Concept:** Store and replay important experiences more often

**Benefits:**
- Learn from rare but important situations
- More sample efficient
- Better for deep RL

### 6. Deep Q-Network (DQN)
**Concept:** Replace Q-table with neural network

**Benefits:**
- Generalizes to unseen states
- Scalable to larger state spaces
- State-of-the-art performance

**Requirements:**
- Add TensorFlow/PyTorch dependency
- More complex implementation
- Needs more training episodes

## Testing Your New Algorithm

### 1. Unit Test
```bash
python -c "from players import RLPlayerRewardShaping;
           p = RLPlayerRewardShaping(1); print('Success!')"
```

### 2. Quick Training Test
```bash
python train_model.py --rl-type reward_shaping --episodes 100 --eval-interval 50
```

### 3. Full Comparison
```bash
# Train both algorithms
python train_model.py --rl-type basic --episodes 10000 --save models/basic.pkl
python train_model.py --rl-type reward_shaping --episodes 10000 --save models/shaped.pkl

# Compare performance in main.py
# (select each model and play against Minimax)
```

## Best Practices

### 1. Follow the Interface
Your RL player must implement all methods from `RLPlayer` base class

### 2. Preserve Model Compatibility
- Save/load should work with pickle or appropriate format
- Model files should be self-contained

### 3. Document Your Algorithm
Add docstrings explaining:
- What algorithm you implemented
- Key differences from basic Q-learning
- Expected hyperparameter ranges
- Known limitations

### 4. Version Your Models
Save models with descriptive names:
```
models/
    basic_v1.pkl
    reward_shaping_v1.pkl
    reward_shaping_v2_tuned.pkl
```

### 5. Log Hyperparameters
Consider adding metadata to saved models:
```python
model_data = {
    'q_table': self.q_table,
    'hyperparameters': {
        'learning_rate': self.learning_rate,
        'discount_factor': self.discount_factor,
        'epsilon': self.epsilon
    },
    'algorithm': 'reward_shaping',
    'version': '1.0'
}
```

## Troubleshooting

### Import Errors
```bash
# Make sure your new file is in players/ directory
ls players/rl_player_reward_shaping.py

# Check players/__init__.py exports it
grep RLPlayerRewardShaping players/__init__.py
```

### Algorithm Not Available
```bash
# Check it's in the choices list
python train_model.py --help | grep rl-type
```

### Model Won't Load
- Ensure save/load use same serialization format
- Check file permissions
- Verify model file isn't corrupted

## Summary

The training system is designed for easy extension:

1. ✅ **Decoupled:** Factory pattern separates creation from usage
2. ✅ **Flexible:** Add new algorithms without changing training loop
3. ✅ **Testable:** Each algorithm is self-contained
4. ✅ **Documented:** Template and guides help you get started

Have fun experimenting with new RL algorithms! 🚀
