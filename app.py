from flask import Flask, render_template, request
import pickle
import numpy as np

popular_df = pickle.load(open('./popular.pkl', 'rb'))
pt = pickle.load(open('pt.pkl', 'rb'))
books = pickle.load(open('books.pkl', 'rb'))
similarity_scores = pickle.load(open('similarity_scores.pkl', 'rb'))

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html',
                           book_name=list(popular_df['Book-Title'].values),
                           author=list(popular_df['Book-Author'].values),
                           image=list(popular_df['Image-URL-M'].values),
                           votes=list(popular_df['num_ratings'].values),
                           rating=list(popular_df['avg_rating'].values)
                           )

@app.route('/recommend')
def recommend_ui():
    return render_template('recommend.html')

@app.route('/recommend_books', methods=['post'])
def recommend():
    user_input = request.form.get('user_input')
    print(f"User input: '{user_input}'")
    print(f"Available titles: {pt.index.tolist()}")
    print(f"PT Index type: {type(pt.index)}")
    
    # Handle case sensitivity and whitespace
    user_input_clean = user_input.strip().lower()
    pt_index_lower = [str(title).strip().lower() for title in pt.index]
    
    print(f"Cleaned user input: '{user_input_clean}'")
    print(f"First 5 cleaned pt.index: {pt_index_lower[:5]}")
    
    # Check if book exists (case-insensitive)
    if user_input_clean not in pt_index_lower:
        print(f"Book '{user_input}' not found in available titles")
        return render_template('recommend.html', data=[], error="Book not found. Please try another title.")
    
    # Find the index safely
    matching_indices = np.where(np.array(pt_index_lower) == user_input_clean)[0]
    if len(matching_indices) == 0 or user_input_clean == "":
        print(f"No matching indices found for '{user_input}'")
        return render_template('recommend.html', data=[], error="Book not found. Please try another title.")
    
    index = matching_indices[0]
    print(f"Found index: {index}, book title: {pt.index[index]}")
    
    similar_items = sorted(list(enumerate(similarity_scores[index])), key=lambda x: x[1], reverse=True)[1:5]

    data = []
    for i in similar_items:
        item = []
        temp_df = books[books['Book-Title'] == pt.index[i[0]]]
        item.extend(list(temp_df.drop_duplicates('Book-Title')['Book-Title'].values))
        item.extend(list(temp_df.drop_duplicates('Book-Title')['Book-Author'].values))
        item.extend(list(temp_df.drop_duplicates('Book-Title')['Image-URL-M'].values))

        data.append(item)
        books['Image-URL-S'] = books['Image-URL-S'].str.replace('http://', 'https://') 

    print(data)

    return render_template('recommend.html', data=data)

if __name__ == '__main__':
    app.run(debug=True)
