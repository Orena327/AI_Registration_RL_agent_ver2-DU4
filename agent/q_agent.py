import random
import pickle
import os

class QAgent:
    def __init__(self, actions, learning_rate=0.1, discount_factor=0.9, exploration_rate=1.0, exploration_decay=0.99, filename="q_table.pkl"):
        self.actions = actions
        self.lr = learning_rate
        self.gamma = discount_factor
        self.epsilon = exploration_rate
        self.epsilon_decay = exploration_decay
        self.filename = filename
        self.q_table = self.load_q_table()
        self.submitted_in_episode = False # Pro kontrolu chybějících polí a jednoho submitu


    def get_state_key(self, state):
        fields_tuple = tuple(sorted(state["fields_filled"].items()))
        key = (
            state["cookies_clicked"],
            state["scrolled"],
            fields_tuple,
            state["form_submitted"],
            # přidáno pro rozlišení chybějících polí a validačních hlášek
            state.get("missing_required_field", False),
            state.get("validation_error_displayed", False)
        )
        return key

    def choose_action(self, state):
        state_key = self.get_state_key(state)

        if state_key not in self.q_table:
            self.q_table[state_key] = {action: 0.0 for action in self.actions}

        # pokud už bylo odesláno, nemá znovu submitovat
        possible_actions = [a for a in self.actions if not (self.submitted_in_episode and a == "submit")]    

        if random.random() < self.epsilon:
            return random.choice(possible_actions)
        else:
            return max(possible_actions, key=lambda a: self.q_table[state_key][a])

    def update(self, state, action, reward, next_state):
        state_key = self.get_state_key(state)
        next_state_key = self.get_state_key(next_state)

        if next_state_key not in self.q_table:
            self.q_table[next_state_key] = {a: 0.0 for a in self.actions}

        q_current = self.q_table[state_key][action]
        q_next_max = max(self.q_table[next_state_key].values())

        new_q = q_current + self.lr * (reward + self.gamma * q_next_max - q_current)
        self.q_table[state_key][action] = new_q

        self.epsilon *= self.epsilon_decay
        
        if action == "submit":
            self.submitted_in_episode = True

    def reset_episode_flags(self):
        self.submitted_in_episode = False

    def save_q_table(self):
        with open(self.filename, "wb") as f:
            pickle.dump(self.q_table, f)

    def load_q_table(self):
        if os.path.exists(self.filename):
            with open(self.filename, "rb") as f:
                return pickle.load(f)
        else:
            return {}
