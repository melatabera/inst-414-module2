import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import scipy 

# Step 1: Choose Dataset & Filter

# dataset (young adult novels from goodreads)
df = pd.read_json("goodreads_books_young_adult.json", lines=True)

# filter columns -- pick 100 books
young_adult_novels = df[['book_id', 'title', 'similar_books', 'publication_year', 'ratings_count']]
sample = young_adult_novels.sample(n=1000, random_state=42)
id_to_title = dict(zip(df['book_id'].astype(str), df['title']))


# Step 2: Build NetworkX Graph

G = nx.DiGraph()

max_recommend = 10
max_nodes = 2000

# Adding nodes
for _, row in sample.iterrows():
    G.add_node (
        str(row['book_id']),
        title=row['title'],
        publication_year = row['publication_year'],
        ratings_count=row['ratings_count']
    )

# Adding edges

# in every row (one book) of the sampled books dataframe
for _, row in sample.iterrows():
    # convert current book_id into a string
    source = str(row['book_id'])

    # go through recommendations and converts to string
    if isinstance(row['similar_books'], list):
        for target in row['similar_books'][:max_recommend]:
            target = str(target)

            if not G.has_node(target):
                if G.number_of_nodes() >= max_nodes:
                    continue
                G.add_node(target)
            G.add_edge(source, target)


print(f"Nodes: {G.number_of_nodes()}")
print(f"Edges: {G.number_of_edges()}")

# Step 3: Centrality metrics + Ranking Importance
centrality_degree = nx.degree_centrality(G)
centrality_betweeness = nx.betweenness_centrality(G)
centrality_pagerank = nx.pagerank(G)

def importance(centrality_measure, n=10):
    top = sorted(centrality_measure.items(), key=lambda x: x[1], reverse=True)[:n]
    return [(id_to_title.get(node, G.nodes[node].get('title', node)), round(score, 10)) for node, score in top]

print(f"Top 10 Book by Degree Centrality: ")
for title, score in importance(centrality_degree):
    print(f" {title} - {score:.7f}")

print('\n')

print(f"Top 10 Book by Betweenness Centrality: ")
for title, score in importance(centrality_betweeness):
    print(f" {title} - {score:.7f}")

print('\n')

print(f"Top 10 Book by PageRank: ")
for title, score in importance(centrality_pagerank):
    print(f" {title} - {score:.7f}")

