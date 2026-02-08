from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime
import os

scheduler = BackgroundScheduler()

def delete_expired_files(app):
    """删除过期的文件和PDF"""
    with app.app_context():
        from models import File, db
        
        # 查找需要删除的文件
        expired_files = File.query.filter(
            File.delete_at <= datetime.utcnow()
        ).all()
        
        deleted_count = 0
        for file_record in expired_files:
            try:
                # 删除原文件
                if file_record.file_path and os.path.exists(file_record.file_path):
                    os.remove(file_record.file_path)
                
                # 删除PDF文件
                if file_record.pdf_path and os.path.exists(file_record.pdf_path):
                    os.remove(file_record.pdf_path)
                
                deleted_count += 1
            except Exception as e:
                print(f"删除文件失败 {file_record.id}: {str(e)}")
        
        # 从数据库删除记录
        if expired_files:
            for file_record in expired_files:
                db.session.delete(file_record)
            db.session.commit()
            print(f"已删除 {deleted_count} 个过期文件")

def init_scheduler(app):
    """初始化定时任务"""
    # 每小时检查一次需要删除的文件
    scheduler.add_job(
        func=delete_expired_files,
        trigger=IntervalTrigger(hours=1),
        args=[app],
        id='delete_expired_files',
        name='删除过期文件',
        replace_existing=True
    )
    scheduler.start()

