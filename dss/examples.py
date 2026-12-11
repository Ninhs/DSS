"""Ví dụ Mesa 3.5.3 chạy bằng python examples.py."""
import pandas as pd
from mesa.agent import Agent
from mesa.batchrunner import batch_run
from mesa.datacollection import DataCollector
from mesa.discrete_space import CellAgent, OrthogonalVonNeumannGrid, PropertyLayer
from mesa.model import Model


def model_example():
    class Clock(Model):
        def __init__(self):
            super().__init__(rng=42)
            self.times = []

        def step(self):
            self.times.append(self.time)

    model = Clock()
    model.run_for(2)
    return pd.DataFrame({"Thời điểm chạy step()": model.times})


def agent_example():
    model = Model()
    agent = Agent(model)
    return pd.DataFrame([{"ID": agent.unique_id, "Số agent đăng ký": len(model.agents)}])


def activation_example():
    class Recorder(Agent):
        def record(self, order):
            order.append(self.unique_id)

    model = Model(rng=42)
    Recorder.create_agents(model, 5)
    ordered, shuffled = [], []
    model.agents.do("record", ordered)
    model.agents.shuffle_do("record", shuffled)
    return pd.DataFrame({"do": ordered, "shuffle_do": shuffled})


def discrete_space_example():
    model = Model(rng=42)
    grid = OrthogonalVonNeumannGrid((3, 3), torus=False, random=model.random)
    agent = CellAgent(model)
    agent.cell = grid[(1, 1)]
    neighbors = sorted(cell.coordinate for cell in agent.cell.neighborhood)
    before = agent.cell.coordinate
    agent.move_to(grid[(2, 1)])
    return (
        pd.DataFrame(neighbors, columns=["x", "y"]),
        pd.DataFrame([{"ID": agent.unique_id, "Từ ô": before, "Đến ô": agent.cell.coordinate}]),
    )


def property_layer_example():
    dimensions = (2, 2)
    model = Model(rng=42)
    grid = OrthogonalVonNeumannGrid(dimensions, random=model.random)
    grid.add_property_layer(PropertyLayer("resource", dimensions, default_value=0, dtype=int))
    grid[(1, 0)].resource = 7
    return pd.DataFrame(
        [(x, y, grid[(x, y)].resource) for x in range(2) for y in range(2)],
        columns=["x", "y", "Tài nguyên"],
    )


def events_example():
    model = Model(rng=42)
    history = []

    def record(label):
        history.append({"Sự kiện": label, "Thời điểm": model.time})

    def absolute_event():
        record("Tuyệt đối")

    def relative_event():
        record("Tương đối")

    model.schedule_event(absolute_event, at=1.5)
    model.schedule_event(relative_event, after=0.5)
    model.run_until(2)
    return pd.DataFrame(history)


class PointAgent(Agent):
    def __init__(self, model):
        super().__init__(model)
        self.points = 0

    def step(self):
        self.points += self.model.gain


class PointModel(Model):
    def __init__(self, gain=1, population=3, rng=42):
        super().__init__(rng=rng)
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
    model.run_for(3)
    return (
        model.datacollector.get_model_vars_dataframe().rename_axis("Bước").reset_index(),
        model.datacollector.get_agent_vars_dataframe().reset_index(),
    )


def batch_example():
    results = batch_run(
        PointModel,
        parameters={"gain": [1, 2], "population": [2, 4]},
        rng=[42],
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
        property_layer_example,
        events_example,
        data_example,
        batch_example,
    ):
        print(f"\n{example.__name__}")
        output = example()
        for frame in output if isinstance(output, tuple) else (output,):
            print(frame.to_string(index=False))
