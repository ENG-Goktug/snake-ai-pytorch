import torch
import torch.nn as nn
import torch.optim as optim
import torch.nn.functional as F
import os


# 1. THE BRAIN: Neural Network Architecture
class Linear_QNet(nn.Module):
    def __init__(self, input_size, hidden_size, output_size):
        super().__init__()
        # We have 11 inputs (state), a hidden layer, and 3 outputs (action)
        self.linear1 = nn.Linear(input_size, hidden_size)
        self.linear2 = nn.Linear(hidden_size, output_size)

    def forward(self, x):
        # Activation function: ReLU (Rectified Linear Unit)
        x = F.relu(self.linear1(x))
        x = self.linear2(x)
        return x

    def save(self, file_name='model.pth'):
        # Save the brain so we don't have to retrain from scratch every time
        model_folder_path = './model'
        if not os.path.exists(model_folder_path):
            os.makedirs(model_folder_path)

        file_name = os.path.join(model_folder_path, file_name)
        torch.save(self.state_dict(), file_name)


# 2. THE TEACHER: Q-Learning Trainer
class QTrainer:
    def __init__(self, model, lr, gamma):
        self.lr = lr  # Learning rate (how fast it learns)
        self.gamma = gamma  # Discount rate (how much it cares about future rewards)
        self.model = model
        self.optimizer = optim.Adam(model.parameters(), lr=self.lr)
        self.criterion = nn.MSELoss()  # Mean Squared Error Loss

    def train_step(self, state, action, reward, next_state, done):
        # Convert lists to PyTorch tensors
        state = torch.tensor(state, dtype=torch.float)
        next_state = torch.tensor(next_state, dtype=torch.float)
        action = torch.tensor(action, dtype=torch.long)
        reward = torch.tensor(reward, dtype=torch.float)

        # Handle single state vs batch of states
        if len(state.shape) == 1:
            state = torch.unsqueeze(state, 0)
            next_state = torch.unsqueeze(next_state, 0)
            action = torch.unsqueeze(action, 0)
            reward = torch.unsqueeze(reward, 0)
            done = (done,)

        # 1: Get predicted Q values with current state
        pred = self.model(state)

        # 2: Update Q values based on the reward received
        target = pred.clone()
        for idx in range(len(done)):
            Q_new = reward[idx]
            if not done[idx]:
                # Deep Q-Learning Formula: Bellman Equation
                Q_new = reward[idx] + self.gamma * torch.max(self.model(next_state[idx]))

            target[idx][torch.argmax(action[idx]).item()] = Q_new

        # 3: Backpropagation (Update the weights)
        self.optimizer.zero_grad()
        loss = self.criterion(target, pred)
        loss.backward()
        self.optimizer.step()