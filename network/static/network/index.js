// wait for page to load
document.addEventListener('DOMContentLoaded', function() {
    
    console.log('JavaScript loaded');
    
    // load posts when page opens
    loadPosts('all');
    
    // create new post
    const submitBtn = document.querySelector('#submit-post');
    console.log('Submit button:', submitBtn);
    
    if (submitBtn) {
        submitBtn.addEventListener('click', function() {
            console.log('Button clicked');
            const content = document.querySelector('#post-content').value;
            console.log('Content:', content);
            
            if (content.trim() === '') {
                alert('Post cannot be empty');
                return;
            }
            
            fetch('/create_post', {
                method: 'POST',
                body: JSON.stringify({
                    content: content
                })
            })
            .then(response => response.json())
            .then(data => {
                console.log('Response:', data);
                if (data.error) {
                    alert(data.error);
                } else {
                    document.querySelector('#post-content').value = '';
                    loadPosts('all');
                }
            });
        });
    }
});

// function to load posts from server
function loadPosts(page, pageNum = 1) {
    let url = '/posts/all/?page=' + pageNum;
    
    fetch(url)
    .then(response => response.json())
    .then(data => {
        console.log('Posts loaded:', data);
        
        const container = document.querySelector('#posts-container');
        if (!container) return;
        
        container.innerHTML = '';
        
        if (data.posts.length === 0) {
            container.innerHTML = '<p>No posts yet.</p>';
            return;
        }
        
        data.posts.forEach(function(post) {
            const postDiv = document.createElement('div');
            postDiv.className = 'card mb-2';
            
            postDiv.innerHTML = `
                <div class="card-body">
                    <strong>${post.user}</strong>
                    <p class="mt-2">${post.content}</p>
                    <p class="text-muted small">${post.timestamp}</p>
                    <div>
                        <button class="like-btn" data-post-id="${post.id}">Like</button>
                        <span class="likes-count ms-2">${post.likes} likes</span>
                    </div>
                </div>
            `;
            
            container.appendChild(postDiv);
        });
        
        // setup like buttons
        document.querySelectorAll('.like-btn').forEach(function(btn) {
            btn.addEventListener('click', function(e) {
                e.stopPropagation();
                const postId = btn.getAttribute('data-post-id');
                
                fetch('/like/' + postId, {
                    method: 'PUT',
                    body: JSON.stringify({
                        like: true
                    })
                })
                .then(response => response.json())
                .then(data => {
                    const likesSpan = btn.parentElement.querySelector('.likes-count');
                    likesSpan.innerHTML = data.likes + ' likes';
                });
            });
        });
    });
}
