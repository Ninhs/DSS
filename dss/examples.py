"""Ví dụ độc lập cho các thành phần chính của Mesa 3.3.1."""
import pandas as pd
from mesa.agent import Agent
from mesa.batchrunner import batch_run
from mesa.datacollection import DataCollector
from mesa.discrete_space import CellAgent, OrthogonalVonNeumannGrid
from mesa.model import Model
from mesa.space import MultiGrid


def model_example():
    class Clock(Model):
        def step(self):
            pass

    model = Clock(seed=42)
    model.step()
    return pd.DataFrame([{"Bước": model.steps, "Đang chạy": model.running}])


def agent_example():
    model = Model()
    agent = Agent(model)
    return pd.DataFrame([{"ID": agent.unique_id, "Số agent đăng ký": len(model.agents)}])


def activation_example():
    class Recorder(Agent):
        def record(self, order):
            order.append(self.unique_id)

    model = Model(seed=42)
    Recorder.create_agents(model, 5)
    ordered, shuffled = [], []
    model.agents.do("record", ordered)
    model.agents.shuffle_do("record", shuffled)
    return pd.DataFrame({"do": ordered, "shuffle_do": shuffled})


def discrete_space_example():
    model = Model(seed=42)
    grid = OrthogonalVonNeumannGrid((3, 3), torus=False, random=model.random)
    agent = CellAgent(model)
    agent.cell = grid[(1, 1)]
    neighbors = [cell.coordinate for cell in agent.cell.neighborhood]
    return pd.DataFrame(neighbors, columns=["x", "y"])


def legacy_space_example():
    grid = MultiGrid(3, 3, torus=False)
    model = Model()
    agent = Agent(model)
    grid.place_agent(agent, (1, 1))
    grid.move_agent(agent, (2, 1))
    return pd.DataFrame([{"ID": agent.unique_id, "x": agent.pos[0], "y": agent.pos[1]}])


class PointAgent(Agent):
    def __init__(self, model):
        super().__init__(model)
        self.points = 0

    def step(self):
        self.points += self.model.gain


class PointModel(Model):
    def __init__(self, gain=1, population=3, seed=42):
        super().__init__(seed=seed)
        self.gain = gain
        PointAgent.create_agents(self, population)
        self.datacollector = DataCollector(
            model_reporters={"Total": self.total_points},
            agent_reporters={"Points": "points"},
        )
        self.datacollector.collect(self)

    def total_points(self):
        return sum(agent.points for agent in self.agents)

    def step(self):
        self.agents.do("step")
        self.datacollector.collect(self)


def data_example():
    model = PointModel()
    for _ in range(3):
        model.step()
    return (
        model.datacollector.get_model_vars_dataframe().rename_axis("Bước").reset_index(),
        model.datacollector.get_agent_vars_dataframe().reset_index(),
    )


def batch_example():
    results = batch_run(
        PointModel,
        parameters={"gain": [1, 2], "population": [2, 4], "seed": 42},
        iterations=1,
        max_steps=3,
        number_processes=1,
        display_progress=False,
    )
    return pd.DataFrame(results)[["RunId", "gain", "population", "Step", "Total"]].drop_duplicates()


if __name__ == "__main__":
    for example in (
        model_example,
        agent_example,
        activation_example,
        discrete_space_example,
        legacy_space_example,
        data_example,
        batch_example,
    ):
        print(f"\n{example.__name__}")
        output = example()
        for frame in output if isinstance(output, tuple) else (output,):
            print(frame.to_string(index=False))
