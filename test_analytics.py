"""
Unit tests for YouTube Analytics Dashboard.
Run with: pytest test_analytics.py -v
"""

import pytest
import pandas as pd
from datetime import datetime
from error_handler import (
    validate_channel_id,
    validate_date_range,
    validate_numeric_input,
    safe_divide,
    ValidationError
)
from ui_helpers import format_large_number


class TestValidation:
    """Test validation functions."""
    
    def test_validate_channel_id_valid(self):
        """Test valid channel ID."""
        assert validate_channel_id("UC1234567890123456789012") == True
    
    def test_validate_channel_id_empty(self):
        """Test empty channel ID raises error."""
        with pytest.raises(ValidationError):
            validate_channel_id("")
    
    def test_validate_channel_id_none(self):
        """Test None channel ID raises error."""
        with pytest.raises(ValidationError):
            validate_channel_id(None)
    
    def test_validate_date_range_valid(self):
        """Test valid date range."""
        from datetime import date
        start = date(2024, 1, 1)
        end = date(2024, 12, 31)
        assert validate_date_range(start, end) == True
    
    def test_validate_date_range_invalid(self):
        """Test invalid date range raises error."""
        from datetime import date
        start = date(2024, 12, 31)
        end = date(2024, 1, 1)
        with pytest.raises(ValidationError):
            validate_date_range(start, end)
    
    def test_validate_numeric_input_valid(self):
        """Test valid numeric input."""
        assert validate_numeric_input(100, min_val=0, max_val=1000) == True
    
    def test_validate_numeric_input_below_min(self):
        """Test numeric input below minimum raises error."""
        with pytest.raises(ValidationError):
            validate_numeric_input(-10, min_val=0)
    
    def test_validate_numeric_input_above_max(self):
        """Test numeric input above maximum raises error."""
        with pytest.raises(ValidationError):
            validate_numeric_input(1500, max_val=1000)
    
    def test_validate_numeric_input_non_numeric(self):
        """Test non-numeric input raises error."""
        with pytest.raises(ValidationError):
            validate_numeric_input("not a number")


class TestUtilityFunctions:
    """Test utility functions."""
    
    def test_format_large_number_thousands(self):
        """Test formatting thousands."""
        assert format_large_number(1500) == "1.5K"
    
    def test_format_large_number_millions(self):
        """Test formatting millions."""
        assert format_large_number(2500000) == "2.5M"
    
    def test_format_large_number_billions(self):
        """Test formatting billions."""
        assert format_large_number(3500000000) == "3.5B"
    
    def test_format_large_number_small(self):
        """Test formatting small numbers."""
        assert format_large_number(500) == "500"
    
    def test_safe_divide_normal(self):
        """Test normal division."""
        assert safe_divide(10, 2) == 5.0
    
    def test_safe_divide_by_zero(self):
        """Test division by zero returns default."""
        assert safe_divide(10, 0, default=0.0) == 0.0
    
    def test_safe_divide_custom_default(self):
        """Test division by zero with custom default."""
        assert safe_divide(10, 0, default=999) == 999


class TestDataProcessing:
    """Test data processing functions."""
    
    def test_engagement_rate_calculation(self):
        """Test engagement rate calculation."""
        from metrics_calculator import calculate_engagement_rate
        
        df = pd.DataFrame({
            'view_count': [1000, 2000, 3000],
            'like_count': [100, 200, 300],
            'comment_count': [10, 20, 30]
        })
        
        result = calculate_engagement_rate(df)
        
        assert 'engagement_rate' in result.columns
        assert result['engagement_rate'].iloc[0] == pytest.approx(11.0, rel=0.1)
    
    def test_engagement_rate_zero_views(self):
        """Test engagement rate with zero views."""
        from metrics_calculator import calculate_engagement_rate
        
        df = pd.DataFrame({
            'view_count': [0, 1000],
            'like_count': [10, 100],
            'comment_count': [5, 10]
        })
        
        result = calculate_engagement_rate(df)
        
        assert result['engagement_rate'].iloc[0] == 0.0
        assert result['engagement_rate'].iloc[1] > 0


class TestExportFunctions:
    """Test export functionality."""
    
    def test_export_to_csv(self):
        """Test CSV export."""
        from ui_helpers import export_to_csv
        
        df = pd.DataFrame({
            'title': ['Video 1', 'Video 2'],
            'views': [1000, 2000]
        })
        
        csv_data = export_to_csv(df)
        
        assert isinstance(csv_data, bytes)
        assert b'title' in csv_data
        assert b'Video 1' in csv_data
    
    def test_export_to_excel(self):
        """Test Excel export."""
        from ui_helpers import export_to_excel
        
        df = pd.DataFrame({
            'title': ['Video 1', 'Video 2'],
            'views': [1000, 2000]
        })
        
        try:
            excel_data = export_to_excel(df)
            assert isinstance(excel_data, bytes)
            assert len(excel_data) > 0
        except ImportError:
            pytest.skip("openpyxl not installed")


class TestErrorHandling:
    """Test error handling mechanisms."""
    
    def test_handle_errors_decorator(self):
        """Test error handling decorator."""
        from error_handler import handle_errors
        
        @handle_errors
        def failing_function():
            raise ValueError("Test error")
        
        result = failing_function()
        assert result is None
    
    def test_handle_errors_success(self):
        """Test error handling decorator with successful function."""
        from error_handler import handle_errors
        
        @handle_errors
        def successful_function():
            return "success"
        
        result = successful_function()
        assert result == "success"


class TestDatabaseQueries:
    """Test database query functions."""
    
    @pytest.mark.skipif(True, reason="Requires database connection")
    def test_get_all_channels(self):
        """Test fetching all channels."""
        from ui_helpers import get_all_channels
        
        df = get_all_channels()
        
        assert isinstance(df, pd.DataFrame)
        if not df.empty:
            assert 'channel_id' in df.columns
            assert 'channel_name' in df.columns
    
    @pytest.mark.skipif(True, reason="Requires database connection")
    def test_get_videos_by_channel(self):
        """Test fetching videos by channel."""
        from ui_helpers import get_videos_by_channel
        
        # This would need a valid channel_id
        df = get_videos_by_channel("UC_test_id")
        
        assert isinstance(df, pd.DataFrame)


class TestEdgeCases:
    """Test edge cases and boundary conditions."""
    
    def test_empty_dataframe_handling(self):
        """Test handling of empty dataframes."""
        df = pd.DataFrame()
        
        # Should not raise errors
        assert df.empty == True
        assert len(df) == 0
    
    def test_null_value_handling(self):
        """Test handling of null values."""
        df = pd.DataFrame({
            'views': [1000, None, 3000],
            'likes': [100, 200, None]
        })
        
        df_filled = df.fillna(0)
        
        assert df_filled['views'].iloc[1] == 0
        assert df_filled['likes'].iloc[2] == 0
    
    def test_large_numbers(self):
        """Test handling of very large numbers."""
        large_num = 999999999999
        formatted = format_large_number(large_num)
        
        assert 'B' in formatted or 'T' in formatted


# Integration Tests
class TestIntegration:
    """Integration tests for complete workflows."""
    
    @pytest.mark.skipif(True, reason="Requires full environment setup")
    def test_complete_channel_analysis_workflow(self):
        """Test complete workflow from fetch to export."""
        # This would test:
        # 1. Fetch channel data
        # 2. Store in database
        # 3. Retrieve and process
        # 4. Generate analytics
        # 5. Export results
        pass


# Performance Tests
class TestPerformance:
    """Test performance of critical functions."""
    
    def test_large_dataset_processing(self):
        """Test processing large datasets."""
        import time
        
        # Create large dataframe
        df = pd.DataFrame({
            'view_count': range(10000),
            'like_count': range(10000),
            'comment_count': range(10000)
        })
        
        start_time = time.time()
        
        from metrics_calculator import calculate_engagement_rate
        result = calculate_engagement_rate(df)
        
        end_time = time.time()
        processing_time = end_time - start_time
        
        # Should process 10k rows in under 1 second
        assert processing_time < 1.0
        assert len(result) == 10000


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
