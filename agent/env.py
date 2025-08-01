from agent.config import load_appsettings

config = load_appsettings()

class RegistrationEnvironment:
    def __init__(self):
        self.actions = config["agent"]["actions"]
        self.rewards = config["agent"]["reward_table"]
        self.max_steps = config["agent"]["max_steps"]
        self.reset()

    def reset(self):
        self.state = {
            "cookies_clicked": False,
            "scrolled": False,
            "fields_filled": {
                "email": False,
                "password": False,
                "password_confirm": False,
                "first_name": False,
                "last_name": False,
                "phone": False,
                "gdpr": False
            },
            "form_submitted": False
        }
        self.current_step = 0
        return self.state

    def step(self, action):
        reward = 0

        if action == "click_cookies":
            if not self.state["cookies_clicked"]:
                self.state["cookies_clicked"] = True
                reward += self.rewards.get("click_cookies", 0)
            else:
                reward += self.rewards.get("skip_cookies", 0)

        elif action == "scroll":
            if not self.state["scrolled"]:
                self.state["scrolled"] = True
                reward += self.rewards.get("scroll_success", 0)
            else:
                reward += self.rewards.get("scroll_fail", 0)

        elif action.startswith("fill_"):
            field = action.replace("fill_", "")
            if field in self.state["fields_filled"]:
                if not self.state["fields_filled"][field]:
                    self.state["fields_filled"][field] = True
                    reward += self.rewards.get("fill_correct_field", 0)
                else:
                    reward += self.rewards.get("fill_wrong_field", 0)
            else:
                reward += self.rewards.get("fill_wrong_field", 0)

        elif action == "submit":
            self.state["form_submitted"] = True
            if all(self.state["fields_filled"].values()):
                reward += self.rewards.get("submit_with_validation_messages", 0)
            else:
                reward += self.rewards.get("submit_without_fields", 0)

        else:
            reward -= 1  # penalizovat za neznámou akci

        self.current_step += 1
        done = self.current_step >= self.max_steps or self.state["form_submitted"]

        return self.state, reward, done
    
    def get_state(self):
        return {
            "cookies_clicked": self.state["cookies_clicked"],
            "filled_fields_count": sum(self.state["fields_filled"].values()),
            "form_submitted": self.state["form_submitted"]
        }