# Neo4j and the Cypher Query Language
Neo4j is a graph database. Instead of tables it stores data as nodes, relationships and properties, which makes it a good fit for highly connected data such as social networks, recommendation engines, fraud detection and knowledge graphs.
A node represents an entity and can have one or more labels, such as Person or Movie. A relationship connects two nodes, always has a direction and a type, such as ACTED_IN or FRIENDS_WITH. Both nodes and relationships can store properties as key-value pairs.
Cypher is Neo4j's declarative query language. It uses ASCII-art patterns: nodes are written in round brackets, (p:Person), and relationships in square brackets with arrows, -[:ACTED_IN]->.
CREATE adds new nodes and relationships, for example CREATE (p:Person {name: 'Ali'}).
MATCH finds patterns in the graph, WHERE filters them and RETURN chooses what to output, for example MATCH (p:Person)-[:ACTED_IN]->(m:Movie) WHERE m.year > 2000 RETURN p.name, m.title.
MERGE creates a pattern only if it does not already exist, which avoids duplicates. SET updates properties, and DELETE or DETACH DELETE removes nodes and their relationships.
Graph databases avoid expensive SQL joins because relationships are stored directly, so traversing many hops stays fast.
