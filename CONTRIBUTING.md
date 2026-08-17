# Contributing to Grandmaster AI Duel

First off, thank you for considering contributing to this project! Open-source relies on the community, and any help is hugely appreciated. 

## 🐛 Current Known Bugs & Help Wanted

I am currently tracking a specific environmental bug related to the **Streamlit UI** and **AutoGen** package installations. 

Because this project strictly requires **Python 3.14**, some pre-compiled binaries for my dependencies are failing during the `pip install` process. This occasionally causes the virtual environment to fail to map the `autogen` module correctly, which then crashes the Streamlit execution.

**I am actively looking for contributors to help with:**
* Finding a stable workaround for installing AutoGen in Python 3.14 without build tool failures.
* Optimizing the Streamlit session state so the UI handles agent delays more gracefully.
* Any general UI/UX improvements to the dashboard.

## 🛠️ How to Contribute

1. **Fork the Repository:** Click the "Fork" button at the top right of this page.
2. **Clone your Fork:** `git clone https://github.com/ankurdey01/Grandmaster-AI-Duel.git`
3. **Create a Branch:** `git checkout -b fix-streamlit-bug`
4. **Make your Changes:** Implement your fix or feature.
5. **Test your Changes:** Ensure the Streamlit app launches successfully and the agents can communicate. 
6. **Push to your Fork:** `git push origin fix-streamlit-bug`
7. **Open a Pull Request:** Go to the original repository and click "Compare & pull request".

## 📝 Code Style
* Please ensure your Python code is clean and well-commented.
* If you add new dependencies to fix a bug, please update `requirements.txt`.

Thank you for helping make this AI chess duel the best it can be!