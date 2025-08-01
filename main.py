import datetime
import os
from log_episode import log_episode
from agent.env import RegistrationEnvironment
from agent.q_agent import QAgent
from agent.config import load_appsettings
from collections import Counter
import matplotlib.pyplot as plt


def episode_name(state):
    if state["form_submitted"]:
        if all(state["fields_filled"].values()):
            return "🟢 Úspěšná registrace"
        elif any(state["fields_filled"].values()):
            return "🟡 Neúplná registrace"
        else:
            return "🔴 Odesláno bez vyplnění"
    elif any(state["fields_filled"].values()):
        return "🟠 Vyplněno, ale neodesláno"
    elif state["scrolled"]:
        return "🔵 Pouze scroll"
    else:
        return "⚪ Nic neudělal"

def main():    
    print(f"🚀 Spouštím hlavní smyčku")
    config = load_appsettings()
    env = RegistrationEnvironment()
    actions = config["agent"]["actions"]
    agent = QAgent(actions)

    
    # 💾 Načtení Q-tabule ze souboru (pokud existuje)
    agent.load_q_table()
    start_q_table_size = len(agent.q_table)
    print(f"📂 Načítám Q-tabuli ze souboru...")
    print(f"📦 Q-tabule na začátku: {start_q_table_size} stavů")

    episodes = 10 # Počet epizod učení snížen ze 100 na 10, abych mohla kontrolovat si průběh v konzoli

    results_counter = Counter()
    action_counter = Counter()

    reward_history = []

    for episode in range(episodes):
        state = env.reset()
        total_reward = 0
        done = False

        print(f"\n🔁 Epizoda {episode + 1}")

        while not done:
            action = agent.choose_action(state)
            next_state, reward, done = env.step(action)
            agent.update(state, action, reward, next_state)

            state = next_state
            total_reward += reward
            action_counter[action] += 1


            simplified_state = env.get_state()
            print(f"➡️  Akce: {action}, 🎯 Odměna: {reward}, 📊 Stav: {simplified_state}")
            

        result = episode_name(state)
        results_counter[result] += 1
        reward_history.append(total_reward)
        print(f"\n✅ Celková odměna za epizodu: {total_reward}")
        print(f"📋 Výsledek: {result}")
        
        log_episode(
            episode_number=episode,
            total_reward=total_reward,
            actions_taken=dict(action_counter),
            fields_filled=state.get("fields_filled", {}),
            submitted=state.get("form_submitted", False)
            )

  
  #💾 Uložíme Q-tabuli až po všech epizodách:
    agent.save_q_table()
    end_q_table_size = len(agent.q_table)  

    print("\n========")
    print(f"\n💾 Ukládám Q-tabuli s {end_q_table_size} stavy")  # výpis velikosti Q-tabule na konci
    print(f"📈 Růst Q-tabule: z {start_q_table_size} na {end_q_table_size} stavů (nárůst o {end_q_table_size - start_q_table_size})")

    print("\n📊 Souhrn výsledků epizod:")
    for result, count in results_counter.items():
        print(f"  {result}: {count}x")

    print("\n🧠 Frekvence použití akcí:")
    for action, count in action_counter.items():
        print(f"  {action}: {count}x")
    
    return reward_history


 # Vizualizace odměn po epizodách
def show_reward_plot(reward_history, show_plot=True):
    if not reward_history:
        print("⚠️  Graf nebyl vykreslen – seznam odměn je prázdný.")
        return

    plt.figure(figsize=(10, 5))
    plt.plot(reward_history, label="Celková odměna za epizodu")
    plt.xlabel("Epizoda")
    plt.ylabel("Celková odměna")
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    plt.title(f"Vývoj odměn během učení - {now}") 
    plt.legend()
    plt.grid(True)
    plt.tight_layout()
    

    filename = datetime.datetime.now().strftime("reward_plot_%Y-%m-%d_%H%M%S.png")
    output_path = os.path.join("graphs", filename)
    plt.savefig(output_path)

    print(f"\n🖼️  Graf uložen jako obrázek: {output_path}")
    
    if show_plot:
        plt.show()
    else:
        plt.close()
  

if __name__ == "__main__":
    reward_history = main()
    show_reward_plot(reward_history,show_plot=False)

print("\n====================================================\n")