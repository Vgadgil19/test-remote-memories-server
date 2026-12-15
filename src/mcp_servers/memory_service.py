from mcp_servers.database import get_connection


def save_memory(title : str, content : str, memory_type : str = "general", occured_at : str | None = None, importance : int = 3, tag : str | None = None):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO memories(title, content, memory_type, occured_at, importance) VALUES (?, ?, ?, ?, ?)
            """,
            (title, content, memory_type, occured_at, importance) 
        )
        memory_id = cursor.lastrowid
        
    if tag and tag.strip():
        tag_id = create_tag(tag.strip())['id']
        add_tag_to_mem(memory_id, tag_id)
        
        with get_connection() as conn:
            related_memories = conn.execute(
                """ 
                SELECT memory_id
                FROM memory_tags
                WHERE tag_id = ?
                AND memory_id != ?
                """, (tag_id, memory_id)
            ).fetchall()
        
        for row in related_memories:
            link_memories(
                memory_id,
                row["memory_id"],
                "shares_tag"
            )
    return memory_id

def get_memory(memory_id : int):
    with get_connection() as conn:
        cursor = conn.execute(
            """ 
            SELECT * FROM memories WHERE id = ?
            """, (memory_id,)
        )
        memory = cursor.fetchone()
    if not memory:
        return None
    return dict(memory)

def search_memory(query : str, limit : int = 10):
    search_term = f"%{query}%"
    with get_connection() as conn:
        cursor = conn.execute(
            """ 
            SELECT * FROM memories WHERE title LIKE ? OR content LIKE ? ORDER BY importance DESC, created_at DESC LIMIT ?
            """, (search_term, search_term, limit)
        )
        memories = cursor.fetchall()
    return [dict(mem)for mem in memories]

def update_memory( memory_id : int, title : str | None = None, content : str | None = None, memory_type : str | None = None, occurred_at : str | None = None, importance : int |None = None):
    updates = {}
    if title is not None:
        updates['title'] = title
    if content is not None:
        updates['content'] = content
    if memory_type is not None:
        updates['memory_type'] = memory_type
    if occurred_at is not None:
        updates['occured_at'] = occurred_at
    if importance is not None:
        updates['importance'] = importance
    if not updates:
        return False
    set_clause = ",".join(f"{column} = ?" for column in updates)
    values = list(updates.values())
    values.append(memory_id)
    
    with get_connection() as conn:
        cursor = conn.execute(
            f""" 
            UPDATE memories SET {set_clause}, updated_at = CURRENT_TIMESTAMP WHERE id = ?
            """, values
        )
        updated = cursor.rowcount
    return updated > 0
    
def delete_memory(memory_id : int):
    with get_connection() as conn:
        cursor = conn.execute(
            """ 
            DELETE FROM memories WHERE id = ?
            """, (memory_id,)
        )
        deleted = cursor.rowcount > 0
        
        if deleted:
            conn.execute(
                """ 
                DELETE FROM tags
                WHERE id NOT IN (
                    SELECT DISTINCT tag_id
                    FROM memory_tags
                )
                """
            )
    return deleted
    

def create_tag(name : str):
    with get_connection() as conn:
        cursor = conn.execute(
            """ 
            INSERT OR IGNORE INTO tags (name) VALUES (?)
            """, (name.strip(),)
        ).fetchone()
        cur = conn.execute(
            "SELECT id FROM tags WHERE name = ? COLLATE NOCASE", (name.strip(),)
        ).fetchone()
        
    return {"id" : cur["id"]}


def add_tag_to_mem(memory_id : int, tag_id : int):
    with get_connection() as conn:
        cursor = conn.execute(
            """ 
            INSERT OR IGNORE INTO memory_tags (memory_id, tag_id) VALUES (?,?)
            """, (memory_id, tag_id)
        )
        added = cursor.rowcount
    return added > 0

def get_memory_tags(memory_id : int):
    with get_connection() as conn:
        cursor = conn.execute(
            """ 
            SELECT tags.id, tags.name FROM tags JOIN memory_tags ON tags.id = memory_tags.tag_id WHERE memory_tags.memory_id = ? 
            """, (memory_id, )
        )
        tags = cursor.fetchall()
    return [dict(tag) for tag in tags]

def remove_tag_from_memory(memory_id : int, tag_id : int):
    with get_connection() as conn:
        cursor = conn.execute(
            """ 
            DELETE FROM memory_tags WHERE memory_id = ? AND tag_id = ?
            """, (memory_id, tag_id)
        )
        
        conn.execute(
            """ 
            DELETE FROM tags
            WHERE id = ?
            AND id NOT IN(
                SELECT tag_id FROM memory_tags
            )
            """, (tag_id)
        )
        removed = cursor.rowcount
    return removed > 0


# def search_memories_by_tag(tag_name : str):
#     with get_connection() as conn:
#         cursor = conn.execute(
#             """ 
#             SELECT DISTINCT memories.* FROM memories JOIN memory_tags ON memories.id = memory_tags.memory_id JOIN tags ON memory_tags.tag_id = tag_id WHERE tags.name = ? COLLATE NOCASE ORDER BY memories.importance DESC, memories.created_at DESC
#             """, (tag_name.strip(),)
#         )
#         tags = cursor.fetchall()
#     return [dict(tag) for tag in tags]

def search_memories_by_tag(tag_name: str):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            SELECT DISTINCT memories.*
            FROM memories
            JOIN memory_tags
                ON memories.id = memory_tags.memory_id
            JOIN tags
                ON memory_tags.tag_id = tags.id
            WHERE tags.name = ? COLLATE NOCASE
            ORDER BY memories.importance DESC,
                     memories.created_at DESC
            """,
            (tag_name.strip(),)
        )

        memories = cursor.fetchall()

    return [dict(memory) for memory in memories]

def link_memories(source_memory_id : int, target_memory_id : int, relation : str = 'related_to'):
    with get_connection() as conn:
        cursor = conn.execute(
            """ 
            INSERT OR IGNORE INTO memory_links
            (source_memory_id, target_memory_id, relation) VALUES (?,?,?)
            """, (source_memory_id, target_memory_id, relation)
        )
        created = cursor.rowcount
    return created > 0

def get_memory_links(memory_id : int):
    with get_connection() as conn:
        cursor = conn.execute(
            """ 
            SELECT
            id, 
            source_memory_id,
            target_memory_id,
            relation
            FROM memory_links 
            WHERE source_memory_id = ? OR
                  target_memory_id = ?
            """, (memory_id, memory_id)
        )
        links = cursor.fetchall()
    return [dict(link) for link in links]

def delete_memory_link(link_id : int):
    with get_connection() as conn:
        cursor = conn.execute(
            """ 
            DELETE FROM memory_links 
            WHERE id = ?
            """, (link_id,)
        )
        deleted = cursor.rowcount
    return deleted>0

def list_all_memories():
    with get_connection() as conn:
        cursor = conn.execute(
           " SELECT * FROM memories ORDER BY id"
        )
        return [dict(row) for row in cursor.fetchall()]

def list_all_tags():
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT * FROM tags ORDER BY id"
        )
        return [dict(row) for row in cursor.fetchall()]

def list_all_memory_links():
    with get_connection() as conn:
        cursor = conn.execute(
            "SELECT * FROM memory_links ORDER BY id"
        )
        return [dict(row) for row in cursor.fetchall()]

# if __name__ == "__main__":

#     print("\n--- Creating memories ---")

#     m1 = save_memory(
#         title="Smoke Test A",
#         content="Testing memory service"
#     )

#     m2 = save_memory(
#         title="Smoke Test B",
#         content="Testing memory relationships"
#     )

#     print(get_memory(m1))
#     print(get_memory(m2))

#     print("\n--- Updating memory ---")

#     print(update_memory(m1, importance=5))

#     print("\n--- Testing text search ---")

#     # print(search_memories("Smoke Test"))

#     print("\n--- Testing tags ---")

#     tag = create_tag("SMOKE_TEST")

#     print(add_tag_to_mem(m1, tag["id"]))
#     print(get_memory_tags(m1))
#     print(search_memories_by_tag("SMOKE_TEST"))

#     print("\n--- Testing memory links ---")

#     print(link_memories(m1, m2, "related_to"))
#     print(get_memory_links(m1))

#     print("\n--- Cleanup ---")

#     links = get_memory_links(m1)

#     for link in links:
#         delete_memory_link(link["id"])

#     remove_tag_from_memory(m1, tag["id"])

#     print(delete_memory(m1))
#     print(delete_memory(m2))

#     print("\nSmoke test completed.")

# if __name__ == "__main__":

#     # Add memory-tag relationships
#     add_tag_to_mem(memory_id=1, tag_id=1)
#     add_tag_to_mem(memory_id=2, tag_id=1)
#     add_tag_to_mem(memory_id=2, tag_id=4)

#     print("\n--- Memory Tags ---")

#     print("Memory 1:", get_memory_tags(1))
#     print("Memory 2:", get_memory_tags(2))

#     print("\n--- Search by Python ---")

#     python_memories = search_memories_by_tag("Python")

#     for memory in python_memories:
#         print(memory)

#     print("\n--- Search by JAVA ---")

#     java_memories = search_memories_by_tag("JAVA")

#     for memory in java_memories:
#         print(memory)

# if __name__ == "__main__":
#     with get_connection() as conn:
#         rows = conn.execute(
#             """
#             SELECT memories.id, memories.title, tags.name
#             FROM memories
#             JOIN memory_tags
#                 ON memories.id = memory_tags.memory_id
#             JOIN tags
#                 ON memory_tags.tag_id = tags.id
#             WHERE tags.name = ? COLLATE NOCASE
#             """,
#             ("JAVA",)
#         ).fetchall()

#     for row in rows:
#         print(dict(row))


# if __name__ == '__main__':
#     add_tag_to_mem(memory_id=1, tag_id=1)
#     add_tag_to_mem(memory_id=2, tag_id=2)
#     add_tag_to_mem(memory_id=3, tag_id=1)

#     print("Tags added successfully!")

# if __name__ == "__main__":
#     with get_connection() as conn:
#         memories = conn.execute(
#             "SELECT id, title FROM memories"
#         ).fetchall()

#         tags = conn.execute(
#             "SELECT id, name FROM tags"
#         ).fetchall()

#     print("Memories:")
#     for memory in memories:
#         print(dict(memory))

#     print("\nTags:")
#     for tag in tags:
#         print(dict(tag))
    # tags = get_memory_tags(2)
    # print("Before : ", tags)
    
    # if tags : 
    #     result = remove_tag_from_memory(
    #         memory_id=2,
    #         tag_id= tags[0]['id']
    #     )
    #     print("Removed:", result)
    #     print("After:", get_memory_tags(2))
    # tag = create_tag("Python")
    # result = add_tag_to_mem(
    #     memory_id=2,
    #     tag_id=tag['id']
    # )
    # print(result)
    # result = update_memory(
    #     memory_id=2,
    #     title="MCP with SQL",
    #     importance=5
    # )
    # print(result)
    # print(get_memory(2))
#     results = search_memory('SQLite')
#     for memories in results:
#         print(memories)

    # get_mem = save_memory(
    #     title="Test Input",
    #     content="Inserted the test input.",
    #     memory_type="Testing",
    #     importance=1
    # )
    # print("Before deletion:", get_memory(get_mem))
    # res = delete_memory(get_mem)
    # print("Deleted:", res)
    # print("After deletion:", get_memory(get_mem))

#     # print(f"Database Record added with the ID : {get_mem}")
#     print(result)
