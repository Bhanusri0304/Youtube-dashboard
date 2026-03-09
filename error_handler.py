"""
Error handling and validation utilities for YouTube Analytics Dashboard.
Provides comprehensive error handling, logging, and user-friendly error messages.
"""

import streamlit as st
import logging
from functools import wraps
from typing import Callable, Any
import traceback

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass


class APIError(Exception):
    """Custom exception for API-related errors."""
    pass


class DatabaseError(Exception):
    """Custom exception for database-related errors."""
    pass


def handle_errors(func: Callable) -> Callable:
    """
    Decorator to handle errors gracefully and display user-friendly messages.
    
    Usage:
        @handle_errors
        def my_function():
            # function code
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        try:
            return func(*args, **kwargs)
        except ValidationError as e:
            st.error(f"❌ Validation Error: {str(e)}")
            logger.warning(f"Validation error in {func.__name__}: {str(e)}")
            return None
        except APIError as e:
            st.error(f"🔌 API Error: {str(e)}")
            st.info("💡 Tip: Check your API key and quota limits")
            logger.error(f"API error in {func.__name__}: {str(e)}")
            return None
        except DatabaseError as e:
            st.error(f"💾 Database Error: {str(e)}")
            st.info("💡 Tip: Check your database connection settings")
            logger.error(f"Database error in {func.__name__}: {str(e)}")
            return None
        except Exception as e:
            st.error(f"⚠️ Unexpected Error: {str(e)}")
            logger.error(f"Unexpected error in {func.__name__}: {str(e)}\n{traceback.format_exc()}")
            
            with st.expander("🔍 Error Details (for debugging)"):
                st.code(traceback.format_exc())
            
            return None
    
    return wrapper


def validate_channel_id(channel_id: str) -> bool:
    """
    Validate YouTube channel ID format.
    
    Args:
        channel_id: YouTube channel ID to validate
        
    Returns:
        True if valid, raises ValidationError otherwise
    """
    if not channel_id:
        raise ValidationError("Channel ID cannot be empty")
    
    if not isinstance(channel_id, str):
        raise ValidationError("Channel ID must be a string")
    
    # YouTube channel IDs are typically 24 characters starting with UC
    if not channel_id.startswith('UC') and len(channel_id) != 24:
        st.warning("⚠️ Channel ID format may be incorrect. YouTube channel IDs typically start with 'UC' and are 24 characters long.")
    
    return True


def validate_date_range(start_date, end_date) -> bool:
    """
    Validate date range inputs.
    
    Args:
        start_date: Start date
        end_date: End date
        
    Returns:
        True if valid, raises ValidationError otherwise
    """
    if start_date > end_date:
        raise ValidationError("Start date cannot be after end date")
    
    return True


def validate_numeric_input(value: Any, min_val: float = None, max_val: float = None, field_name: str = "Value") -> bool:
    """
    Validate numeric input with optional range checking.
    
    Args:
        value: Value to validate
        min_val: Minimum allowed value (optional)
        max_val: Maximum allowed value (optional)
        field_name: Name of the field for error messages
        
    Returns:
        True if valid, raises ValidationError otherwise
    """
    try:
        num_value = float(value)
    except (ValueError, TypeError):
        raise ValidationError(f"{field_name} must be a number")
    
    if min_val is not None and num_value < min_val:
        raise ValidationError(f"{field_name} must be at least {min_val}")
    
    if max_val is not None and num_value > max_val:
        raise ValidationError(f"{field_name} must be at most {max_val}")
    
    return True


def show_loading_spinner(message: str = "Loading..."):
    """
    Context manager for showing loading spinner.
    
    Usage:
        with show_loading_spinner("Fetching data..."):
            # long running operation
    """
    return st.spinner(message)


def show_progress_bar(total: int, message: str = "Processing..."):
    """
    Create a progress bar for long-running operations.
    
    Args:
        total: Total number of items to process
        message: Message to display
        
    Returns:
        Tuple of (progress_bar, status_text)
    """
    progress_bar = st.progress(0)
    status_text = st.empty()
    status_text.text(f"{message} 0/{total}")
    
    return progress_bar, status_text


def update_progress(progress_bar, status_text, current: int, total: int, message: str = "Processing..."):
    """
    Update progress bar and status text.
    
    Args:
        progress_bar: Streamlit progress bar object
        status_text: Streamlit text object
        current: Current progress
        total: Total items
        message: Status message
    """
    progress = current / total
    progress_bar.progress(progress)
    status_text.text(f"{message} {current}/{total} ({progress*100:.1f}%)")


def confirm_action(message: str, key: str = None) -> bool:
    """
    Show confirmation dialog for destructive actions.
    
    Args:
        message: Confirmation message
        key: Unique key for the button
        
    Returns:
        True if confirmed, False otherwise
    """
    st.warning(f"⚠️ {message}")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("✅ Confirm", key=f"confirm_{key}", use_container_width=True):
            return True
    
    with col2:
        if st.button("❌ Cancel", key=f"cancel_{key}", use_container_width=True):
            return False
    
    return False


def display_help_section():
    """Display help section with FAQs and usage instructions."""
    st.markdown("### ❓ Help & FAQs")
    
    with st.expander("🔍 How do I find my YouTube Channel ID?"):
        st.markdown("""
        1. Go to your YouTube channel
        2. Click on your profile picture
        3. Go to "Settings" → "Advanced settings"
        4. Your Channel ID will be displayed there
        
        Alternatively, your channel ID is in the URL:
        - `youtube.com/channel/YOUR_CHANNEL_ID_HERE`
        """)
    
    with st.expander("📊 What is Engagement Rate?"):
        st.markdown("""
        Engagement Rate measures how actively viewers interact with your content.
        
        **Formula:** `(Likes + Comments) / Views × 100`
        
        - **High engagement (>5%):** Excellent audience interaction
        - **Medium engagement (2-5%):** Good audience interest
        - **Low engagement (<2%):** Consider improving content strategy
        """)
    
    with st.expander("🔄 How often should I refresh my data?"):
        st.markdown("""
        - **Daily:** For active channels with frequent uploads
        - **Weekly:** For most channels to track trends
        - **Monthly:** For established channels with stable metrics
        
        Note: YouTube API has quota limits, so avoid excessive refreshes.
        """)
    
    with st.expander("⚠️ Troubleshooting Common Issues"):
        st.markdown("""
        **"API Quota Exceeded"**
        - Wait 24 hours for quota reset
        - Consider using cached data
        
        **"Channel Not Found"**
        - Verify your Channel ID is correct
        - Ensure the channel is public
        
        **"Database Connection Error"**
        - Check your database credentials in .env file
        - Ensure database server is running
        """)
    
    with st.expander("💡 Tips for Better Analytics"):
        st.markdown("""
        - Compare your metrics against similar channels
        - Track engagement trends over time
        - Identify your top-performing content
        - Analyze posting frequency impact
        - Monitor audience growth patterns
        """)


def log_user_action(action: str, details: dict = None):
    """
    Log user actions for analytics and debugging.
    
    Args:
        action: Action description
        details: Additional details dictionary
    """
    log_message = f"User action: {action}"
    if details:
        log_message += f" | Details: {details}"
    
    logger.info(log_message)


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers, returning default if denominator is zero.
    
    Args:
        numerator: Numerator value
        denominator: Denominator value
        default: Default value to return if division fails
        
    Returns:
        Result of division or default value
    """
    try:
        if denominator == 0:
            return default
        return numerator / denominator
    except (TypeError, ZeroDivisionError):
        return default


def format_error_message(error: Exception, context: str = "") -> str:
    """
    Format error message for user display.
    
    Args:
        error: Exception object
        context: Additional context about where error occurred
        
    Returns:
        Formatted error message
    """
    error_type = type(error).__name__
    error_msg = str(error)
    
    if context:
        return f"{context}: {error_type} - {error_msg}"
    
    return f"{error_type}: {error_msg}"
