"""SEO Analysis MCP Server using FastMCP."""

import httpx
from bs4 import BeautifulSoup
from mcp.server.fastmcp import FastMCP
from shared_lib import validate_url, get_user_agent
from typing import Dict, List

# Initialize FastMCP server
mcp = FastMCP("seo")

USER_AGENT = get_user_agent("seo")


async def fetch_page_content(url: str) -> str:
    """Fetch HTML content from URL."""
    headers = {"User-Agent": USER_AGENT}
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            response = await client.get(url, headers=headers)
            response.raise_for_status()
            return response.text
        except httpx.HTTPError as e:
            raise Exception(f"Failed to fetch page: {str(e)}")


@mcp.tool()
async def analyze_page_seo(url: str) -> str:
    """Analyze basic SEO elements of a webpage.
    
    Args:
        url: The URL to analyze
        
    Returns:
        SEO analysis report
    """
    if not validate_url(url):
        return "Error: Invalid URL format."
    
    try:
        html_content = await fetch_page_content(url)
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Extract SEO elements
        title = soup.find('title')
        title_text = title.get_text().strip() if title else "No title found"
        
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        meta_desc_text = meta_desc.get('content', '').strip() if meta_desc else "No meta description found"
        
        # Count headings
        h1_tags = soup.find_all('h1')
        h2_tags = soup.find_all('h2')
        h3_tags = soup.find_all('h3')
        
        # Images without alt text
        images = soup.find_all('img')
        images_without_alt = [img for img in images if not img.get('alt')]
        
        # Internal and external links
        links = soup.find_all('a', href=True)
        internal_links = []
        external_links = []
        
        for link in links:
            href = link['href']
            if href.startswith('http') and url not in href:
                external_links.append(href)
            elif not href.startswith(('http', 'mailto:', 'tel:')):
                internal_links.append(href)
        
        # Format report
        report = f"""SEO Analysis for: {url}

**Title**: {title_text}
Length: {len(title_text)} characters {'✓' if 30 <= len(title_text) <= 60 else '⚠️'}

**Meta Description**: {meta_desc_text}
Length: {len(meta_desc_text)} characters {'✓' if 120 <= len(meta_desc_text) <= 160 else '⚠️'}

**Headings Structure**:
- H1 tags: {len(h1_tags)} {'✓' if len(h1_tags) == 1 else '⚠️'}
- H2 tags: {len(h2_tags)}
- H3 tags: {len(h3_tags)}

**Images**:
- Total images: {len(images)}
- Images without alt text: {len(images_without_alt)} {'✓' if len(images_without_alt) == 0 else '⚠️'}

**Links**:
- Internal links: {len(internal_links)}
- External links: {len(external_links)}

**Recommendations**:"""
        
        recommendations = []
        if len(title_text) < 30 or len(title_text) > 60:
            recommendations.append("- Optimize title length (30-60 characters)")
        if len(meta_desc_text) < 120 or len(meta_desc_text) > 160:
            recommendations.append("- Optimize meta description length (120-160 characters)")
        if len(h1_tags) != 1:
            recommendations.append("- Use exactly one H1 tag per page")
        if len(images_without_alt) > 0:
            recommendations.append(f"- Add alt text to {len(images_without_alt)} images")
        
        if recommendations:
            report += "\n" + "\n".join(recommendations)
        else:
            report += "\n- Great! No major SEO issues found."
        
        return report
        
    except Exception as e:
        return f"Error analyzing page: {str(e)}"


@mcp.tool()
async def extract_keywords(url: str, max_keywords: int = 10) -> str:
    """Extract potential keywords from a webpage.
    
    Args:
        url: The URL to analyze
        max_keywords: Maximum number of keywords to return
        
    Returns:
        List of extracted keywords
    """
    if not validate_url(url):
        return "Error: Invalid URL format."
    
    try:
        html_content = await fetch_page_content(url)
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()
        
        # Get text content
        text = soup.get_text()
        
        # Simple keyword extraction (this could be enhanced with NLP)
        words = text.lower().split()
        word_freq = {}
        
        # Filter and count words
        for word in words:
            # Simple filtering
            word = ''.join(c for c in word if c.isalnum())
            if len(word) > 3 and word.isalpha():
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Sort by frequency
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        top_keywords = sorted_words[:max_keywords]
        
        result = f"Top {max_keywords} keywords from {url}:\n\n"
        for i, (word, count) in enumerate(top_keywords, 1):
            result += f"{i}. {word} (appears {count} times)\n"
        
        return result
        
    except Exception as e:
        return f"Error extracting keywords: {str(e)}"


def main():
    """Run the SEO MCP server."""
    mcp.run()


if __name__ == "__main__":
    main()