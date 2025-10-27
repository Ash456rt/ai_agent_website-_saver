import streamlit as st
import json
import os
import re
from typing import Dict, List, Tuple

# Path to your data file
DATA_FILE = "data.json"

# Free AI Command Processing (No API needed!)
def process_ai_command(command: str, sites: Dict[str, str]) -> Tuple[str, Dict]:
    """
    Process natural language commands using rule-based parsing
    Returns: (action, result_dict)
    """
    command_lower = command.lower().strip()
    
    # Save commands
    if any(word in command_lower for word in ['save', 'add', 'store', 'bookmark']):
        return parse_save_command(command, sites)
    
    # Find commands
    elif any(word in command_lower for word in ['find', 'search', 'show', 'list', 'get']):
        return parse_find_command(command, sites)
    
    # Delete commands
    elif any(word in command_lower for word in ['delete', 'remove', 'clear']):
        return parse_delete_command(command, sites)
    
    # List all commands
    elif any(word in command_lower for word in ['all', 'everything', 'list all']):
        return ("list", {"message": "Showing all bookmarks"})
    
    else:
        return ("error", {"message": "I didn't understand that command. Try 'Save YouTube for videos' or 'Find my coding websites'."})

def parse_save_command(command: str, sites: Dict[str, Dict]) -> Tuple[str, Dict]:
    """Parse save commands and extract name and URLs"""
    command_lower = command.lower()

    # First, try to extract URLs from command (prioritize actual URLs)
    url_matches = re.findall(r'https?://[^\s,]+', command)
    if url_matches:
        name = extract_name_from_command(command)
        purpose = extract_purpose(command)
        return ("save", {
            "name": name,
            "urls": url_matches,
            "description": purpose,
            "message": f"Saving {name} with {len(url_matches)} link(s)"
        })

    # If no URLs found, try predefined website mappings
    website_mappings = {
        'youtube': 'https://youtube.com',
        'github': 'https://github.com',
        'google': 'https://google.com',
        'stackoverflow': 'https://stackoverflow.com',
        'reddit': 'https://reddit.com',
        'twitter': 'https://twitter.com',
        'facebook': 'https://facebook.com',
        'instagram': 'https://instagram.com',
        'linkedin': 'https://linkedin.com',
        'netflix': 'https://netflix.com',
        'amazon': 'https://amazon.com',
        'wikipedia': 'https://wikipedia.org',
        'gmail': 'https://gmail.com',
        'outlook': 'https://outlook.com',
        'discord': 'https://discord.com',
        'twitch': 'https://twitch.tv',
        'spotify': 'https://spotify.com',
        'medium': 'https://medium.com',
        'dev.to': 'https://dev.to',
        'hackernews': 'https://news.ycombinator.com'
    }

    # Extract website name from predefined mappings
    for site_name, url in website_mappings.items():
        if site_name in command_lower:
            # Extract purpose/description
            purpose = extract_purpose(command)
            display_name = site_name.title() + (f" for {purpose}" if purpose else "")

            return ("save", {
                "name": display_name,
                "urls": [url],
                "description": purpose,
                "message": f"Saving {display_name}"
            })

    return ("error", {"message": "I couldn't find a website to save. Try 'Save YouTube for videos' or 'Add GitHub for coding'."})

def parse_find_command(command: str, sites: Dict[str, Dict]) -> Tuple[str, Dict]:
    """Parse find commands and extract search terms"""
    # Extract search terms by removing command words
    words = command.split()
    search_words = []
    
    skip_words = ['find', 'search', 'show', 'list', 'get', 'my', 'the', 'for', 'about', 'with']
    
    for word in words:
        if word.lower() not in skip_words:
            search_words.append(word)
    
    search_terms = ' '.join(search_words)
    
    if not search_terms:
        search_terms = "all"
    
    return ("find", {"search_terms": search_terms})

def parse_delete_command(command: str, sites: Dict[str, Dict]) -> Tuple[str, Dict]:
    """Parse delete commands and extract website name"""
    # Extract website name by removing command words
    words = command.split()
    name_words = []
    
    skip_words = ['delete', 'remove', 'clear', 'the', 'my', 'bookmark']
    
    for word in words:
        if word.lower() not in skip_words:
            name_words.append(word)
    
    name = ' '.join(name_words).title()
    
    if not name:
        return ("error", {"message": "Please specify which bookmark to delete."})
    
    # Check if bookmark exists
    if name in sites:
        return ("delete", {"name": name, "deleted": True, "message": f"Deleted {name}"})
    else:
        return ("delete", {"name": name, "deleted": False, "message": f"Bookmark '{name}' not found"})

def extract_purpose(command: str) -> str:
    """Extract purpose/description from command"""
    # Look for patterns like "for videos", "for coding", etc.
    purpose_patterns = [
        r'for\s+(\w+)',
        r'about\s+(\w+)',
        r'to\s+(\w+)'
    ]
    
    for pattern in purpose_patterns:
        match = re.search(pattern, command.lower())
        if match:
            return match.group(1)
    
    return ""

def extract_name_from_command(command: str) -> str:
    """Extract a name from command when URLs are provided"""
    # Remove common words and extract meaningful name
    words = [w for w in command.split() if w not in ['save', 'add', 'store', 'bookmark', 'for', 'about', 'to']]
    # Remove URL
    words = [w for w in words if not w.startswith('http')]
    return ' '.join(words[:2]).title() or "Website"

# Cache for better performance
@st.cache_data
def load_websites():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    data = json.loads(content)
                    # Convert old format to new format if needed
                    converted_data = {}
                    for name, value in data.items():
                        if isinstance(value, str):
                            # Old format: single URL
                            converted_data[name] = {
                                "urls": [value],
                                "description": "",
                                "created": "Unknown"
                            }
                        elif isinstance(value, dict):
                            # New format: already converted
                            converted_data[name] = value
                    return converted_data
                else:
                    return {}
        except (json.JSONDecodeError, FileNotFoundError) as e:
            st.error(f"Error loading data: {e}")
            return {}
    return {}

# Save websites
def save_websites(data):
    try:
        with open(DATA_FILE, "w") as f:
            json.dump(data, f, indent=4)
        # Clear cache when data is modified
        load_websites.clear()
        return True
    except Exception as e:
        st.error(f"Error saving data: {e}")
        return False

# Validate URL
def is_valid_url(url):
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return url_pattern.match(url) is not None

# Add website with multiple URLs
def add_website(name: str, urls: List[str], description: str = "") -> bool:
    """Add a new website with multiple URLs"""
    if not name or not urls:
        return False
    
    # Validate all URLs
    for url in urls:
        if not is_valid_url(url):
            return False
    
    sites = load_websites()
    sites[name] = {
        "urls": urls,
        "description": description,
        "created": st.session_state.get("current_time", "Unknown")
    }
    
    return save_websites(sites)

# Add URL to existing website
def add_url_to_website(name: str, new_url: str) -> bool:
    """Add a URL to an existing website"""
    if not is_valid_url(new_url):
        return False
    
    sites = load_websites()
    if name in sites:
        sites[name]["urls"].append(new_url)
        save_websites(sites)
        return True
    return False

# Find websites by search terms
def find_websites(sites: Dict[str, Dict], search_terms: str) -> List[Tuple[str, Dict]]:
    """Find websites matching search terms"""
    if not search_terms or search_terms.lower() == "all":
        return list(sites.items())
    
    search_lower = search_terms.lower()
    results = []
    
    for name, data in sites.items():
        # Search in name, description, and URLs
        searchable_text = f"{name} {data.get('description', '')} {' '.join(data.get('urls', []))}".lower()
        if search_lower in searchable_text:
            results.append((name, data))
    
    return results

# Initialize data
sites = load_websites()

# Anime-style CSS
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Roboto:wght@300;400;500;700&display=swap');
    
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 20px;
        text-align: center;
        margin-bottom: 2rem;
        box-shadow: 0 10px 30px rgba(0,0,0,0.3);
        position: relative;
        overflow: hidden;
    }
    
    .main-header::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: linear-gradient(45deg, transparent, rgba(255,255,255,0.1), transparent);
        animation: shine 3s infinite;
    }
    
    @keyframes shine {
        0% { transform: translateX(-100%) translateY(-100%) rotate(45deg); }
        100% { transform: translateX(100%) translateY(100%) rotate(45deg); }
    }
    
    .main-title {
        font-family: 'Orbitron', monospace;
        font-size: 3rem;
        font-weight: 900;
        color: white;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.5);
        margin: 0;
        position: relative;
        z-index: 1;
    }
    
    .main-subtitle {
        font-family: 'Roboto', sans-serif;
        font-size: 1.2rem;
        color: rgba(255,255,255,0.9);
        margin-top: 0.5rem;
        position: relative;
        z-index: 1;
    }
    
    .anime-card {
        background: linear-gradient(145deg, #f0f0f0, #cacaca);
        border-radius: 20px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 8px 8px 16px #bebebe, -8px -8px 16px #ffffff;
        transition: all 0.3s ease;
        border: 2px solid transparent;
    }
    
    .anime-card:hover {
        transform: translateY(-5px);
        box-shadow: 12px 12px 24px #bebebe, -12px -12px 24px #ffffff;
        border-color: #667eea;
    }
    
    .anime-button {
        background: linear-gradient(45deg, #ff6b6b, #ee5a24);
        color: white;
        border: none;
        border-radius: 25px;
        padding: 0.8rem 2rem;
        font-family: 'Roboto', sans-serif;
        font-weight: 500;
        font-size: 1rem;
        cursor: pointer;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        position: relative;
        overflow: hidden;
    }
    
    .anime-button:hover {
        transform: translateY(-2px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.3);
    }
    
    .anime-button:active {
        transform: translateY(0);
    }
    
    .anime-button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        transition: left 0.5s;
    }
    
    .anime-button:hover::before {
        left: 100%;
    }
    
    .anime-input {
        border: 2px solid #e0e0e0;
        border-radius: 15px;
        padding: 0.8rem 1rem;
        font-family: 'Roboto', sans-serif;
        font-size: 1rem;
        transition: all 0.3s ease;
        background: linear-gradient(145deg, #f8f9fa, #e9ecef);
    }
    
    .anime-input:focus {
        border-color: #667eea;
        box-shadow: 0 0 0 3px rgba(102, 126, 234, 0.1);
        outline: none;
    }
    
    .anime-success {
        background: linear-gradient(45deg, #00b894, #00a085);
        color: white;
        padding: 1rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        animation: slideIn 0.5s ease;
    }
    
    .anime-error {
        background: linear-gradient(45deg, #e17055, #d63031);
        color: white;
        padding: 1rem;
        border-radius: 15px;
        margin: 1rem 0;
        box-shadow: 0 4px 15px rgba(0,0,0,0.2);
        animation: shake 0.5s ease;
    }
    
    @keyframes slideIn {
        from { transform: translateX(-100%); opacity: 0; }
        to { transform: translateX(0); opacity: 1; }
    }
    
    @keyframes shake {
        0%, 100% { transform: translateX(0); }
        25% { transform: translateX(-5px); }
        75% { transform: translateX(5px); }
    }
    
    .anime-expander {
        background: linear-gradient(145deg, #f8f9fa, #e9ecef);
        border: 2px solid #e0e0e0;
        border-radius: 15px;
        margin: 0.5rem 0;
        transition: all 0.3s ease;
    }
    
    .anime-expander:hover {
        border-color: #667eea;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
    }
    
    .sparkle {
        position: relative;
        display: inline-block;
    }
    
    .sparkle::after {
        content: '✨';
        position: absolute;
        top: -10px;
        right: -10px;
        animation: sparkle 2s infinite;
    }
    
    @keyframes sparkle {
        0%, 100% { opacity: 0; transform: scale(0); }
        50% { opacity: 1; transform: scale(1); }
    }
</style>
""", unsafe_allow_html=True)

# Anime-style header
st.markdown("""
<div class="main-header">
    <h1 class="main-title sparkle">🌐 My AI Link Agent</h1>
    <p class="main-subtitle">Save and recall your important websites anytime! Now with AI-powered natural language commands.</p>
</div>
""", unsafe_allow_html=True)

# Create tabs for different interfaces
tab1, tab2 = st.tabs(["🤖 AI Chat", "📝 Manual Entry"])

with tab1:
    st.markdown('<div class="anime-card">', unsafe_allow_html=True)
    st.subheader("💬 Chat with your AI Agent")
    st.markdown('<div class="anime-success">✅ Free AI features ready! No API keys or billing required! ✨</div>', unsafe_allow_html=True)
    
    st.write("Try commands like:")
    st.code("""
    "Save YouTube for videos"
    "Add GitHub for coding"
    "Save https://github.com https://stackoverflow.com for coding"
    "Find my code websites" 
    "Delete YouTube"
    "Show all my bookmarks"
    """)
    
    st.info("🤖 This AI understands natural language and supports multiple links per bookmark!")
    st.info("💡 You can save multiple URLs in one command: 'Save https://site1.com https://site2.com for work'")
    
    # Chat input
    chat_command = st.text_input("What would you like to do?", placeholder="Save GitHub for coding...", key="ai_input")
    
    if st.button("🚀 Execute Command", key="ai_execute"):
        if not chat_command:
            st.warning("Please enter a command first!")
        else:
            with st.spinner("Processing your command..."):
                action, result = process_ai_command(chat_command, sites)
                
                if action == "save":
                    name = result.get("name", "")
                    urls = result.get("urls", [])
                    description = result.get("description", "")
                    
                    if name and urls:
                        if add_website(name, urls, description):
                            st.markdown(f'<div class="anime-success">✅ {result.get("message", f"Saved {name}")}</div>', unsafe_allow_html=True)
                            st.rerun()
                        else:
                            st.markdown('<div class="anime-error">❌ Could not save - invalid URLs or missing information</div>', unsafe_allow_html=True)
                    else:
                        st.markdown('<div class="anime-error">❌ Could not save - missing name or URLs</div>', unsafe_allow_html=True)
                        
                elif action == "find":
                    search_terms = result.get("search_terms", "")
                    found_sites = find_websites(sites, search_terms)
                    if found_sites:
                        st.markdown(f'<div class="anime-success">🔍 Found {len(found_sites)} bookmarks matching \'{search_terms}\':</div>', unsafe_allow_html=True)
                        for name, data in found_sites:
                            urls = data.get("urls", [])
                            description = data.get("description", "")
                            st.write(f"**{name}** ({len(urls)} link{'s' if len(urls) != 1 else ''})")
                            if description:
                                st.write(f"*{description}*")
                            for url in urls:
                                st.markdown(f"- [{url}]({url})")
                            st.write("---")
                    else:
                        st.info(f"🔍 No bookmarks found matching '{search_terms}'")
                        
                elif action == "delete":
                    name = result.get("name", "")
                    if name in sites:
                        del sites[name]
                        save_websites(sites)
                        st.markdown(f'<div class="anime-success">🗑️ {result.get("message", f"Deleted {name}")}</div>', unsafe_allow_html=True)
                        st.rerun()
                    else:
                        st.warning(f"⚠️ Bookmark '{name}' not found")
                        
                elif action == "list":
                    st.info("📋 All your saved bookmarks:")
                    for name, data in sites.items():
                        urls = data.get("urls", [])
                        description = data.get("description", "")
                        st.write(f"**{name}** ({len(urls)} link{'s' if len(urls) != 1 else ''})")
                        if description:
                            st.write(f"*{description}*")
                        for url in urls:
                            st.markdown(f"- [{url}]({url})")
                        st.write("---")
                else:
                    st.markdown(f'<div class="anime-error">❌ {result.get("message", "Unknown error")}</div>', unsafe_allow_html=True)
    
    st.markdown('</div>', unsafe_allow_html=True)

with tab2:
    st.markdown('<div class="anime-card">', unsafe_allow_html=True)
    st.subheader("📝 Manual Website Entry")
    
    # Add new website with multiple links
    name = st.text_input("Name your bookmark (e.g., Coding Resources, Video Sites)", key="manual_name")
    description = st.text_input("Description (optional)", placeholder="e.g., All my coding websites", key="manual_desc")
    
    st.write("**Add Website URLs:**")
    
    # Initialize URLs in session state
    if 'temp_urls' not in st.session_state:
        st.session_state.temp_urls = []
    
    # URL input section
    col1, col2 = st.columns([4, 1])
    with col1:
        url_input = st.text_input("Website URL", placeholder="https://www.example.com", key="url_input")
    with col2:
        if st.button("➕ Add URL", key="add_url"):
            if url_input and is_valid_url(url_input):
                if url_input not in st.session_state.temp_urls:
                    st.session_state.temp_urls.append(url_input)
                    st.rerun()
                else:
                    st.warning("URL already added!")
            elif url_input:
                st.error("Please enter a valid URL!")
            else:
                st.warning("Please enter a URL first!")
    
    # Show added URLs
    if st.session_state.temp_urls:
        st.write("**Added URLs:**")
        for i, url in enumerate(st.session_state.temp_urls):
            col1, col2 = st.columns([4, 1])
            with col1:
                st.write(f"{i+1}. {url}")
            with col2:
                if st.button("❌", key=f"remove_url_{i}", help="Remove this URL"):
                    st.session_state.temp_urls.pop(i)
                    st.rerun()

    if st.button("💾 Save Bookmark", key="manual_save"):
        if name and st.session_state.temp_urls:
            if add_website(name, st.session_state.temp_urls, description):
                st.markdown(f'<div class="anime-success">✅ Saved \'{name}\' with {len(st.session_state.temp_urls)} link(s)!</div>', unsafe_allow_html=True)
                st.session_state.temp_urls = []  # Clear the URLs after saving
                st.rerun()
            else:
                st.markdown('<div class="anime-error">❌ Failed to save. Please check your URLs.</div>', unsafe_allow_html=True)
        else:
            st.warning("Please enter a name and at least one URL!")

    # Show saved websites
    st.subheader("📚 Your Saved Bookmarks:")
    if sites:
        for name, data in sites.items():
            urls = data.get("urls", [])
            description = data.get("description", "")
            
            with st.expander(f"📖 {name} ({len(urls)} link{'s' if len(urls) != 1 else ''})"):
                if description:
                    st.write(f"**Description:** {description}")
                
                st.write("**Links:**")
                for i, url in enumerate(urls, 1):
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        st.markdown(f"{i}. [{url}]({url})")
                    with col2:
                        if st.button("🔗", key=f"copy_{name}_{i}", help="Copy URL"):
                            st.code(url)
                
                # Delete button
                if st.button("🗑️ Delete Bookmark", key=f"delete_{name}", help="Delete this bookmark"):
                    del sites[name]
                    save_websites(sites)
                    st.markdown(f'<div class="anime-success">✅ Deleted \'{name}\'</div>', unsafe_allow_html=True)
                    st.rerun()
    else:
        st.write("No bookmarks saved yet.")
    
    st.markdown('</div>', unsafe_allow_html=True)
