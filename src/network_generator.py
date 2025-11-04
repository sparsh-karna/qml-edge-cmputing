"""
Network Topology Generator for Edge Computing Environments
Generates various graph topologies representing edge node networks with:
- Node capacities (processing power)
- Task loads
- Inter-node communication costs
- Multiple topology types: geometric, hierarchical, mesh, star, clustered
"""

import networkx as nx
import numpy as np
import json
import pickle
from typing import Dict, List, Tuple, Optional
from enum import Enum


class TopologyType(Enum):
    """Supported network topology types."""
    GEOMETRIC = "geometric"  # Random geometric graph
    HIERARCHICAL = "hierarchical"  # Hierarchical (edge-fog-cloud)
    MESH = "mesh"  # Full/partial mesh
    STAR = "star"  # Star topology with central hub
    CLUSTERED = "clustered"  # Clustered regions with inter-cluster links
    SCALE_FREE = "scale_free"  # Scale-free (power-law degree distribution)
    SMALL_WORLD = "small_world"  # Small-world (high clustering, short paths)


class EdgeNetworkGenerator:
    """Generate and manage edge computing network topologies."""
    
    def __init__(self, n_nodes: int = 15, n_tasks: int = 10, seed: int = 42):
        """
        Initialize network generator.
        
        Args:
            n_nodes: Number of edge nodes
            n_tasks: Number of tasks to be assigned
            seed: Random seed for reproducibility
        """
        self.n_nodes = n_nodes
        self.n_tasks = n_tasks
        self.seed = seed
        np.random.seed(seed)
        
        self.graph = None
        self.node_capacities = {}
        self.task_loads = []
        self.topology_type = None
        
        self.graph = None
        self.node_capacities = {}
        self.task_loads = []
        self.topology_type = None
        
    def generate_topology(self, topology_type: str = "geometric", **kwargs) -> nx.Graph:
        """
        Generate network topology based on specified type.
        
        Args:
            topology_type: Type of topology (geometric, hierarchical, mesh, star, clustered, scale_free, small_world)
            **kwargs: Additional parameters for specific topology types
                - radius: For geometric graphs (default: 0.4)
                - levels: For hierarchical graphs (default: 3)
                - mesh_probability: For mesh graphs (default: 0.3)
                - n_clusters: For clustered graphs (default: 3)
                - m: For scale-free graphs (default: 2)
                - k: For small-world graphs (default: 4)
                - p: For small-world rewiring probability (default: 0.3)
            
        Returns:
            NetworkX graph representing edge network
        """
        self.topology_type = topology_type
        
        if topology_type == "geometric":
            self.graph = self._generate_geometric(**kwargs)
        elif topology_type == "hierarchical":
            self.graph = self._generate_hierarchical(**kwargs)
        elif topology_type == "mesh":
            self.graph = self._generate_mesh(**kwargs)
        elif topology_type == "star":
            self.graph = self._generate_star(**kwargs)
        elif topology_type == "clustered":
            self.graph = self._generate_clustered(**kwargs)
        elif topology_type == "scale_free":
            self.graph = self._generate_scale_free(**kwargs)
        elif topology_type == "small_world":
            self.graph = self._generate_small_world(**kwargs)
        else:
            raise ValueError(f"Unknown topology type: {topology_type}")
        
        # Add node capacities with heterogeneity
        self._add_node_capacities(**kwargs)
        
        # Add edge weights (communication costs)
        self._add_edge_weights()
        
        return self.graph
    
    def _generate_geometric(self, radius: float = 0.4, **kwargs) -> nx.Graph:
        """Generate random geometric graph."""
        return nx.random_geometric_graph(self.n_nodes, radius, seed=self.seed)
    
    def _generate_hierarchical(self, levels: int = 3, **kwargs) -> nx.Graph:
        """
        Generate hierarchical topology (edge-fog-cloud).
        Creates a tree-like structure with additional cross-level connections.
        """
        graph = nx.Graph()
        nodes_per_level = self._distribute_nodes_hierarchical(levels)
        
        # Create nodes with positions
        current_node = 0
        level_nodes = []
        for level in range(levels):
            nodes_in_level = []
            for i in range(nodes_per_level[level]):
                x = (i + 0.5) / nodes_per_level[level]
                y = 1.0 - (level / levels)
                graph.add_node(current_node, pos=(x, y), level=level)
                nodes_in_level.append(current_node)
                current_node += 1
            level_nodes.append(nodes_in_level)
        
        # Connect hierarchically (each node connects to ~2 nodes in next level)
        for level in range(levels - 1):
            for node in level_nodes[level]:
                # Connect to 2-3 nodes in next level
                n_connections = min(2, len(level_nodes[level + 1]))
                targets = np.random.choice(
                    level_nodes[level + 1], 
                    size=n_connections, 
                    replace=False
                )
                for target in targets:
                    graph.add_edge(node, target)
        
        # Add some cross-connections within levels for redundancy
        for level_nodes_list in level_nodes:
            if len(level_nodes_list) > 2:
                n_cross = max(1, len(level_nodes_list) // 3)
                for _ in range(n_cross):
                    u, v = np.random.choice(level_nodes_list, size=2, replace=False)
                    graph.add_edge(u, v)
        
        return graph
    
    def _generate_mesh(self, mesh_probability: float = 0.3, **kwargs) -> nx.Graph:
        """Generate partial mesh topology."""
        graph = nx.erdos_renyi_graph(self.n_nodes, mesh_probability, seed=self.seed)
        
        # Ensure connectivity
        if not nx.is_connected(graph):
            components = list(nx.connected_components(graph))
            for i in range(len(components) - 1):
                u = list(components[i])[0]
                v = list(components[i + 1])[0]
                graph.add_edge(u, v)
        
        # Add positions for visualization
        pos = nx.spring_layout(graph, seed=self.seed)
        nx.set_node_attributes(graph, pos, 'pos')
        
        return graph
    
    def _generate_star(self, **kwargs) -> nx.Graph:
        """Generate star topology with central hub."""
        graph = nx.star_graph(self.n_nodes - 1)
        
        # Add positions
        pos = {0: (0.5, 0.5)}  # Center
        angle_step = 2 * np.pi / (self.n_nodes - 1)
        for i in range(1, self.n_nodes):
            angle = (i - 1) * angle_step
            pos[i] = (0.5 + 0.4 * np.cos(angle), 0.5 + 0.4 * np.sin(angle))
        nx.set_node_attributes(graph, pos, 'pos')
        
        return graph
    
    def _generate_clustered(self, n_clusters: int = 3, **kwargs) -> nx.Graph:
        """Generate clustered topology with inter-cluster links."""
        graph = nx.Graph()
        nodes_per_cluster = self.n_nodes // n_clusters
        remainder = self.n_nodes % n_clusters
        
        cluster_assignments = []
        current_node = 0
        
        # Create clusters
        for cluster_id in range(n_clusters):
            cluster_size = nodes_per_cluster + (1 if cluster_id < remainder else 0)
            cluster_nodes = []
            
            # Position clusters in a circle
            cluster_angle = 2 * np.pi * cluster_id / n_clusters
            cluster_center_x = 0.5 + 0.35 * np.cos(cluster_angle)
            cluster_center_y = 0.5 + 0.35 * np.sin(cluster_angle)
            
            # Create nodes within cluster
            for i in range(cluster_size):
                angle = 2 * np.pi * i / cluster_size
                x = cluster_center_x + 0.15 * np.cos(angle)
                y = cluster_center_y + 0.15 * np.sin(angle)
                graph.add_node(current_node, pos=(x, y), cluster=cluster_id)
                cluster_nodes.append(current_node)
                current_node += 1
            
            # Create dense connections within cluster
            for i, u in enumerate(cluster_nodes):
                for v in cluster_nodes[i+1:]:
                    if np.random.random() < 0.6:  # High intra-cluster connectivity
                        graph.add_edge(u, v)
            
            cluster_assignments.append(cluster_nodes)
        
        # Create sparse inter-cluster connections
        for i in range(n_clusters):
            for j in range(i + 1, n_clusters):
                # Connect 1-2 nodes between each cluster pair
                n_connections = np.random.randint(1, 3)
                for _ in range(n_connections):
                    u = np.random.choice(cluster_assignments[i])
                    v = np.random.choice(cluster_assignments[j])
                    graph.add_edge(u, v)
        
        return graph
    
    def _generate_scale_free(self, m: int = 2, **kwargs) -> nx.Graph:
        """Generate scale-free network (power-law degree distribution)."""
        graph = nx.barabasi_albert_graph(self.n_nodes, m, seed=self.seed)
        
        # Add positions
        pos = nx.spring_layout(graph, seed=self.seed)
        nx.set_node_attributes(graph, pos, 'pos')
        
        return graph
    
    def _generate_small_world(self, k: int = 4, p: float = 0.3, **kwargs) -> nx.Graph:
        """Generate small-world network (high clustering, short paths)."""
        graph = nx.watts_strogatz_graph(self.n_nodes, k, p, seed=self.seed)
        
        # Add positions in a circle
        pos = {}
        for i in range(self.n_nodes):
            angle = 2 * np.pi * i / self.n_nodes
            pos[i] = (0.5 + 0.4 * np.cos(angle), 0.5 + 0.4 * np.sin(angle))
        nx.set_node_attributes(graph, pos, 'pos')
        
        return graph
    
    def _distribute_nodes_hierarchical(self, levels: int) -> List[int]:
        """Distribute nodes across hierarchical levels."""
        nodes_per_level = []
        remaining = self.n_nodes
        
        # Cloud (top): fewest nodes
        # Fog (middle): moderate nodes
        # Edge (bottom): most nodes
        if levels == 3:
            nodes_per_level = [
                max(1, self.n_nodes // 8),  # Cloud
                max(2, self.n_nodes // 4),  # Fog
                0  # Edge (remainder)
            ]
            nodes_per_level[2] = self.n_nodes - sum(nodes_per_level[:2])
        else:
            # General distribution: exponentially increasing from top to bottom
            total_weight = sum(2**i for i in range(levels))
            for i in range(levels - 1):
                weight = 2**(levels - 1 - i)
                nodes_per_level.append(max(1, int(self.n_nodes * weight / total_weight)))
            nodes_per_level.append(self.n_nodes - sum(nodes_per_level))
        
        return nodes_per_level
    
    def _add_node_capacities(self, capacity_heterogeneity: float = 0.5, **kwargs):
        """
        Add heterogeneous node capacities.
        
        Args:
            capacity_heterogeneity: 0.0 = uniform, 1.0 = highly heterogeneous
        """
        base_capacity = 15
        variation = int(10 * capacity_heterogeneity)
        
        for node in self.graph.nodes():
            if self.topology_type == "hierarchical" and 'level' in self.graph.nodes[node]:
                # Higher levels have more capacity
                level = self.graph.nodes[node]['level']
                level_multiplier = 2 ** level
                capacity = base_capacity * level_multiplier + np.random.randint(0, variation + 1)
            elif self.topology_type == "star" and node == 0:
                # Central hub has higher capacity
                capacity = base_capacity * 3 + np.random.randint(0, variation + 1)
            else:
                # Random capacity with variation
                capacity = base_capacity + np.random.randint(-variation, variation + 1)
            
            self.node_capacities[node] = max(5, capacity)  # Minimum capacity of 5
        
        nx.set_node_attributes(self.graph, self.node_capacities, 'capacity')
    
    def _add_edge_weights(self):
        """Add edge weights based on distance or structure."""
        for u, v in self.graph.edges():
            if 'pos' in self.graph.nodes[u] and 'pos' in self.graph.nodes[v]:
                pos_u = self.graph.nodes[u]['pos']
                pos_v = self.graph.nodes[v]['pos']
                distance = np.sqrt((pos_u[0] - pos_v[0])**2 + (pos_u[1] - pos_v[1])**2)
                self.graph[u][v]['weight'] = round(distance * 10, 2)
            else:
                # Default weight if no position information
                self.graph[u][v]['weight'] = 1.0
    
    def generate_tasks(self, min_load: int = 1, max_load: int = 5, 
                       task_heterogeneity: float = 0.5) -> np.ndarray:
        """
        Generate task loads with configurable heterogeneity.
        
        Args:
            min_load: Minimum task load
            max_load: Maximum task load
            task_heterogeneity: 0.0 = uniform, 1.0 = highly heterogeneous
                - Low: Most tasks have similar loads
                - Medium: Mixed distribution
                - High: Wide variation with some very heavy tasks
            
        Returns:
            Array of task loads
        """
        if task_heterogeneity < 0.3:
            # Low heterogeneity: narrow range around middle
            mid = (min_load + max_load) / 2
            spread = (max_load - min_load) / 4
            self.task_loads = np.random.normal(mid, spread, size=self.n_tasks)
            self.task_loads = np.clip(self.task_loads, min_load, max_load).astype(int)
        elif task_heterogeneity < 0.7:
            # Medium heterogeneity: uniform distribution
            self.task_loads = np.random.randint(min_load, max_load + 1, size=self.n_tasks)
        else:
            # High heterogeneity: power-law distribution with heavy-tail
            # 80% lightweight tasks, 20% heavyweight tasks
            n_light = int(0.8 * self.n_tasks)
            n_heavy = self.n_tasks - n_light
            
            light_tasks = np.random.randint(min_load, min_load + 2, size=n_light)
            heavy_tasks = np.random.randint(max_load - 1, max_load + 1, size=n_heavy)
            
            self.task_loads = np.concatenate([light_tasks, heavy_tasks])
            np.random.shuffle(self.task_loads)
        
        return self.task_loads
    
    def get_network_stats(self) -> Dict:
        """
        Get comprehensive network statistics.
        
        Returns:
            Dictionary containing network metrics
        """
        if self.graph is None:
            raise ValueError("Generate topology first using generate_topology()")
        
        # Basic stats
        stats = {
            'n_nodes': self.n_nodes,
            'n_tasks': self.n_tasks,
            'n_edges': self.graph.number_of_edges(),
            'avg_degree': sum(dict(self.graph.degree()).values()) / self.n_nodes,
            'total_capacity': sum(self.node_capacities.values()),
            'total_load': sum(self.task_loads) if len(self.task_loads) > 0 else 0,
            'capacity_per_node': list(self.node_capacities.values()),
            'task_loads': list(self.task_loads) if len(self.task_loads) > 0 else [],
            'is_connected': nx.is_connected(self.graph),
            'density': nx.density(self.graph),
            'topology_type': self.topology_type
        }
        
        # Advanced graph metrics
        if nx.is_connected(self.graph):
            stats['diameter'] = nx.diameter(self.graph)
            stats['avg_path_length'] = nx.average_shortest_path_length(self.graph)
        else:
            # For disconnected graphs, compute on largest component
            largest_cc = max(nx.connected_components(self.graph), key=len)
            subgraph = self.graph.subgraph(largest_cc)
            stats['diameter'] = nx.diameter(subgraph)
            stats['avg_path_length'] = nx.average_shortest_path_length(subgraph)
            stats['n_components'] = nx.number_connected_components(self.graph)
        
        stats['clustering_coefficient'] = nx.average_clustering(self.graph)
        
        # Capacity and load analysis
        if len(self.task_loads) > 0:
            stats['capacity_utilization'] = stats['total_load'] / stats['total_capacity']
            stats['capacity_std'] = float(np.std(list(self.node_capacities.values())))
            stats['load_std'] = float(np.std(self.task_loads))
            stats['max_task_load'] = int(np.max(self.task_loads))
            stats['min_task_load'] = int(np.min(self.task_loads))
        
        # Degree distribution
        degrees = [d for n, d in self.graph.degree()]
        stats['max_degree'] = max(degrees)
        stats['min_degree'] = min(degrees)
        stats['degree_std'] = float(np.std(degrees))
        
        return stats
    
    def save_topology(self, filepath: str = 'data/topology.gpickle'):
        """
        Save network topology to file.
        
        Args:
            filepath: Path to save the graph
        """
        if self.graph is None:
            raise ValueError("Generate topology first using generate_topology()")
        
        # Use pickle directly (NetworkX 3.x removed write_gpickle)
        import os
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'wb') as f:
            pickle.dump(self.graph, f)
        print(f"Topology saved to {filepath}")
    
    def save_config(self, filepath: str = 'data/network_config.json'):
        """
        Save network configuration to JSON.
        
        Args:
            filepath: Path to save configuration
        """
        # Convert numpy types to native Python types for JSON serialization
        stats = self.get_network_stats()
        
        # Helper function to convert numpy types
        def convert_to_native(obj):
            if isinstance(obj, np.integer):
                return int(obj)
            elif isinstance(obj, np.floating):
                return float(obj)
            elif isinstance(obj, np.ndarray):
                return obj.tolist()
            elif isinstance(obj, dict):
                return {k: convert_to_native(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_to_native(item) for item in obj]
            return obj
        
        config = {
            'n_nodes': int(self.n_nodes),
            'n_tasks': int(self.n_tasks),
            'seed': int(self.seed),
            'node_capacities': {int(k): int(v) for k, v in self.node_capacities.items()},
            'task_loads': self.task_loads.tolist() if len(self.task_loads) > 0 else [],
            'stats': convert_to_native(stats)
        }
        
        # Ensure directory exists
        import os
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"Configuration saved to {filepath}")
    
    @staticmethod
    def load_topology(filepath: str = 'data/topology.gpickle') -> nx.Graph:
        """
        Load network topology from file.
        
        Args:
            filepath: Path to load the graph from
            
        Returns:
            NetworkX graph
        """
        # Use pickle directly (NetworkX 3.x removed read_gpickle)
        with open(filepath, 'rb') as f:
            return pickle.load(f)
    
    @staticmethod
    def load_config(filepath: str = 'data/network_config.json') -> Dict:
        """
        Load network configuration from JSON.
        
        Args:
            filepath: Path to load configuration from
            
        Returns:
            Configuration dictionary
        """
        with open(filepath, 'r') as f:
            return json.load(f)


def create_default_network(n_nodes: int = 15, n_tasks: int = 10, 
                          topology_type: str = "geometric",
                          save: bool = True, **kwargs) -> Tuple[nx.Graph, np.ndarray, Dict]:
    """
    Convenience function to create a default edge network.
    
    Args:
        n_nodes: Number of edge nodes
        n_tasks: Number of tasks
        topology_type: Type of network topology
        save: Whether to save to disk
        **kwargs: Additional parameters for topology generation
        
    Returns:
        Tuple of (graph, task_loads, node_capacities)
    """
    generator = EdgeNetworkGenerator(n_nodes=n_nodes, n_tasks=n_tasks)
    graph = generator.generate_topology(topology_type=topology_type, **kwargs)
    tasks = generator.generate_tasks(**kwargs)
    capacities = generator.node_capacities
    
    if save:
        generator.save_topology()
        generator.save_config()
    
    stats = generator.get_network_stats()
    print("\n=== Network Generation Complete ===")
    print(f"Topology: {topology_type}")
    print(f"Nodes: {stats['n_nodes']}")
    print(f"Tasks: {stats['n_tasks']}")
    print(f"Edges: {stats['n_edges']}")
    print(f"Density: {stats['density']:.3f}")
    print(f"Avg Degree: {stats['avg_degree']:.2f}")
    if 'diameter' in stats:
        print(f"Diameter: {stats['diameter']}")
        print(f"Avg Path Length: {stats['avg_path_length']:.2f}")
    print(f"Clustering: {stats['clustering_coefficient']:.3f}")
    print(f"Total Capacity: {stats['total_capacity']}")
    print(f"Total Load: {stats['total_load']}")
    if 'capacity_utilization' in stats:
        print(f"Capacity Utilization: {stats['capacity_utilization']:.2%}")
    print(f"Connected: {stats['is_connected']}")
    
    return graph, tasks, capacities


def create_test_scenarios() -> List[Dict]:
    """
    Create diverse test scenarios to challenge different solver algorithms.
    
    Returns:
        List of test scenario configurations
    """
    scenarios = [
        {
            'name': 'Quantum-Ready Tiny',
            'description': 'Tiny network for quantum solvers (3 nodes × 6 tasks = 18 qubits)',
            'n_nodes': 3,
            'n_tasks': 6,
            'topology_type': 'geometric',
            'radius': 0.6,
            'task_heterogeneity': 0.4,
            'capacity_heterogeneity': 0.3
        },
        {
            'name': 'Quantum-Ready Small',
            'description': 'Small network for quantum solvers (4 nodes × 5 tasks = 20 qubits)',
            'n_nodes': 4,
            'n_tasks': 5,
            'topology_type': 'hierarchical',
            'levels': 2,
            'task_heterogeneity': 0.5,
            'capacity_heterogeneity': 0.4
        },
        {
            'name': 'Small Geometric',
            'description': 'Small geometric network, easy baseline (classical only)',
            'n_nodes': 5,
            'n_tasks': 10,
            'topology_type': 'geometric',
            'radius': 0.5,
            'task_heterogeneity': 0.3,
            'capacity_heterogeneity': 0.2
        },
        {
            'name': 'Medium Hierarchical',
            'description': 'Hierarchical edge-fog-cloud, realistic deployment (classical only)',
            'n_nodes': 12,
            'n_tasks': 25,
            'topology_type': 'hierarchical',
            'levels': 3,
            'task_heterogeneity': 0.6,
            'capacity_heterogeneity': 0.8
        },
        {
            'name': 'Dense Mesh',
            'description': 'Dense mesh network, high connectivity (classical only)',
            'n_nodes': 10,
            'n_tasks': 30,
            'topology_type': 'mesh',
            'mesh_probability': 0.5,
            'task_heterogeneity': 0.5,
            'capacity_heterogeneity': 0.3
        },
        {
            'name': 'Star Bottleneck',
            'description': 'Star topology, tests central hub congestion (classical only)',
            'n_nodes': 15,
            'n_tasks': 40,
            'topology_type': 'star',
            'task_heterogeneity': 0.8,
            'capacity_heterogeneity': 0.9
        },
        {
            'name': 'Clustered Regions',
            'description': 'Clustered network, geographic distribution (classical only)',
            'n_nodes': 18,
            'n_tasks': 50,
            'topology_type': 'clustered',
            'n_clusters': 4,
            'task_heterogeneity': 0.7,
            'capacity_heterogeneity': 0.6
        },
        {
            'name': 'Scale-Free Large',
            'description': 'Scale-free network, power-law degree distribution (classical only)',
            'n_nodes': 20,
            'n_tasks': 60,
            'topology_type': 'scale_free',
            'm': 3,
            'task_heterogeneity': 0.9,
            'capacity_heterogeneity': 0.7
        },
        {
            'name': 'Small World',
            'description': 'Small-world network, high clustering + short paths (classical only)',
            'n_nodes': 16,
            'n_tasks': 45,
            'topology_type': 'small_world',
            'k': 4,
            'p': 0.3,
            'task_heterogeneity': 0.6,
            'capacity_heterogeneity': 0.5
        },
        {
            'name': 'Stress Test: Overloaded',
            'description': 'High load-to-capacity ratio, resource constrained (classical only)',
            'n_nodes': 8,
            'n_tasks': 80,
            'topology_type': 'geometric',
            'radius': 0.35,
            'min_load': 3,
            'max_load': 8,
            'task_heterogeneity': 0.9,
            'capacity_heterogeneity': 0.3
        },
        {
            'name': 'Stress Test: Sparse Network',
            'description': 'Sparse connectivity, limited routing options (classical only)',
            'n_nodes': 20,
            'n_tasks': 40,
            'topology_type': 'geometric',
            'radius': 0.25,
            'task_heterogeneity': 0.7,
            'capacity_heterogeneity': 0.8
        },
        {
            'name': 'Stress Test: Heterogeneous Tasks',
            'description': 'Extreme task size variation (80/20 rule) (classical only)',
            'n_nodes': 12,
            'n_tasks': 50,
            'topology_type': 'hierarchical',
            'levels': 3,
            'min_load': 1,
            'max_load': 10,
            'task_heterogeneity': 0.95,
            'capacity_heterogeneity': 0.5
        }
    ]
    
    return scenarios


def run_test_scenario(scenario: Dict, verbose: bool = True) -> Tuple[nx.Graph, np.ndarray, Dict, Dict]:
    """
    Run a specific test scenario.
    
    Args:
        scenario: Scenario configuration dictionary
        verbose: Whether to print details
        
    Returns:
        Tuple of (graph, tasks, capacities, stats)
    """
    if verbose:
        print(f"\n{'='*60}")
        print(f"Scenario: {scenario['name']}")
        print(f"Description: {scenario['description']}")
        print(f"{'='*60}")
    
    # Extract parameters
    n_nodes = scenario['n_nodes']
    n_tasks = scenario['n_tasks']
    topology_type = scenario['topology_type']
    
    # Create generator
    generator = EdgeNetworkGenerator(n_nodes=n_nodes, n_tasks=n_tasks)
    
    # Generate topology with scenario parameters
    topology_kwargs = {k: v for k, v in scenario.items() 
                      if k not in ['name', 'description', 'n_nodes', 'n_tasks', 'topology_type', 
                                   'min_load', 'max_load', 'task_heterogeneity']}
    graph = generator.generate_topology(topology_type=topology_type, **topology_kwargs)
    
    # Generate tasks with scenario parameters
    task_kwargs = {k: v for k, v in scenario.items() 
                   if k in ['min_load', 'max_load', 'task_heterogeneity']}
    tasks = generator.generate_tasks(**task_kwargs)
    
    # Get stats
    stats = generator.get_network_stats()
    
    if verbose:
        print(f"\nNetwork Statistics:")
        print(f"  Nodes: {stats['n_nodes']}, Tasks: {stats['n_tasks']}, Edges: {stats['n_edges']}")
        print(f"  Density: {stats['density']:.3f}, Avg Degree: {stats['avg_degree']:.2f}")
        if 'diameter' in stats:
            print(f"  Diameter: {stats['diameter']}, Avg Path: {stats['avg_path_length']:.2f}")
        print(f"  Clustering: {stats['clustering_coefficient']:.3f}")
        print(f"  Total Capacity: {stats['total_capacity']}, Total Load: {stats['total_load']}")
        if 'capacity_utilization' in stats:
            print(f"  Utilization: {stats['capacity_utilization']:.2%}")
            print(f"  Load Range: [{stats['min_task_load']}, {stats['max_task_load']}]")
    
    return graph, tasks, generator.node_capacities, stats


if __name__ == "__main__":
    # Test all scenarios
    scenarios = create_test_scenarios()
    
    print("Available Test Scenarios:")
    print("=" * 70)
    for i, scenario in enumerate(scenarios, 1):
        print(f"{i}. {scenario['name']}")
        print(f"   {scenario['description']}")
        print(f"   Nodes: {scenario['n_nodes']}, Tasks: {scenario['n_tasks']}, "
              f"Topology: {scenario['topology_type']}")
    
    # Run a sample scenario
    print("\n\nRunning sample scenario...")
    sample = scenarios[4]  # Clustered Regions
    graph, tasks, capacities, stats = run_test_scenario(sample)
